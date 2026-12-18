"""Repositório com regras de negócio e SQL sempre parametrizado."""
from datetime import date
from decimal import Decimal, InvalidOperation
import csv
from banco import conectar, inicializar
from modelos import Categoria, Lancamento

class Repositorio:
    """Centraliza validações, cálculos e persistência."""
    def __init__(self, caminho_db=None):
        self.caminho_db = caminho_db
        inicializar(caminho_db)

    def _conn(self):
        """Abre conexão para uma operação."""
        return conectar(self.caminho_db)

    @staticmethod
    def validar_valor(valor):
        """Converte formato brasileiro para centavos, sem float."""
        texto = str(valor).strip().replace("R$", "").replace(" ", "")
        if not texto:
            raise ValueError("Informe um valor.")
        texto = texto.replace(".", "").replace(",", ".")
        try:
            n = Decimal(texto)
        except InvalidOperation as exc:
            raise ValueError("Valor inválido. Use, por exemplo, 1.234,50.") from exc
        if not n.is_finite() or n <= 0 or n * 100 != (n * 100).to_integral_value():
            raise ValueError("O valor deve ser positivo e ter no máximo duas casas decimais.")
        return int(n * 100)

    def categorias(self, tipo=None):
        """Lista categorias, opcionalmente por tipo."""
        with self._conn() as c:
            if tipo:
                rows=c.execute("SELECT id,nome,tipo FROM categorias WHERE tipo=? ORDER BY nome",(tipo,)).fetchall()
            else:
                rows=c.execute("SELECT id,nome,tipo FROM categorias ORDER BY tipo,nome").fetchall()
        return [Categoria(**dict(r)) for r in rows]

    def adicionar_categoria(self,nome,tipo):
        """Cria categoria sem nomes repetidos."""
        nome=nome.strip()
        if not nome or tipo not in ("receita","despesa"): raise ValueError("Informe nome e tipo válidos.")
        try:
            with self._conn() as c: c.execute("INSERT INTO categorias(nome,tipo) VALUES (?,?)",(nome,tipo))
        except Exception as exc:
            if "UNIQUE" in str(exc): raise ValueError("Já existe categoria com esse nome.") from exc
            raise

    def remover_categoria(self,ident):
        """Não remove categoria que tenha lançamentos ou orçamento."""
        with self._conn() as c:
            if c.execute("SELECT COUNT(*) FROM lancamentos WHERE categoria_id=?",(ident,)).fetchone()[0]:
                raise ValueError("Categoria possui lançamentos e não pode ser removida.")
            c.execute("DELETE FROM categorias WHERE id=?",(ident,))

    def adicionar_lancamento(self,descricao,valor,data_iso,tipo,categoria_id):
        """Valida e insere movimentação."""
        descricao=descricao.strip()
        if not descricao: raise ValueError("Informe a descrição.")
        if tipo not in ("receita","despesa"): raise ValueError("Tipo inválido.")
        try: date.fromisoformat(data_iso)
        except ValueError as exc: raise ValueError("Data inválida.") from exc
        cents=self.validar_valor(valor)
        with self._conn() as c:
            cat=c.execute("SELECT tipo FROM categorias WHERE id=?",(categoria_id,)).fetchone()
            if not cat or cat["tipo"]!=tipo: raise ValueError("Categoria incompatível com o tipo.")
            c.execute("INSERT INTO lancamentos(descricao,valor_centavos,data,tipo,categoria_id) VALUES (?,?,?,?,?)",(descricao,cents,data_iso,tipo,categoria_id))

    def editar_lancamento(self,ident,descricao,valor,data_iso,tipo,categoria_id):
        """Atualiza lançamento após aplicar as mesmas validações do cadastro."""
        descricao=descricao.strip()
        if not descricao: raise ValueError("Informe a descrição.")
        try: date.fromisoformat(data_iso)
        except ValueError as exc: raise ValueError("Data inválida.") from exc
        cents=self.validar_valor(valor)
        with self._conn() as c:
            cat=c.execute("SELECT tipo FROM categorias WHERE id=?",(categoria_id,)).fetchone()
            if not cat or cat["tipo"]!=tipo: raise ValueError("Categoria incompatível com o tipo.")
            c.execute("UPDATE lancamentos SET descricao=?,valor_centavos=?,data=?,tipo=?,categoria_id=? WHERE id=?",(descricao,cents,data_iso,tipo,categoria_id,ident))

    def remover_lancamento(self,ident):
        """Remove lançamento."""
        with self._conn() as c: c.execute("DELETE FROM lancamentos WHERE id=?",(ident,))

    def lancamentos_mes(self,ano,mes):
        """Lista lançamentos do mês em ordem cronológica reversa."""
        inicio=f"{ano:04d}-{mes:02d}-01"; fim=f"{ano+(mes==12):04d}-{1 if mes==12 else mes+1:02d}-01"
        with self._conn() as c:
            rows=c.execute("""SELECT l.*,c.nome categoria_nome FROM lancamentos l JOIN categorias c ON c.id=l.categoria_id
            WHERE l.data>=? AND l.data<? ORDER BY l.data DESC,l.id DESC""",(inicio,fim)).fetchall()
        return [Lancamento(r["id"],r["descricao"],r["valor_centavos"],date.fromisoformat(r["data"]),r["tipo"],r["categoria_id"],r["categoria_nome"]) for r in rows]

    def resumo_mes(self,ano,mes):
        """Calcula receitas, despesas e saldo do mês."""
        itens=self.lancamentos_mes(ano,mes)
        r=sum(x.valor_centavos for x in itens if x.tipo=="receita")
        d=sum(x.valor_centavos for x in itens if x.tipo=="despesa")
        return r,d,r-d

    def despesas_categoria(self,ano,mes):
        """Agrupa despesas por categoria do maior para o menor."""
        inicio=f"{ano:04d}-{mes:02d}-01"; fim=f"{ano+(mes==12):04d}-{1 if mes==12 else mes+1:02d}-01"
        with self._conn() as c:
            rows=c.execute("""SELECT c.nome,SUM(l.valor_centavos) total FROM lancamentos l JOIN categorias c ON c.id=l.categoria_id
            WHERE l.tipo='despesa' AND l.data>=? AND l.data<? GROUP BY c.id,c.nome ORDER BY total DESC""",(inicio,fim)).fetchall()
        return [(r["nome"],r["total"]) for r in rows]

    def salvar_orcamento(self,categoria_id,ano,mes,valor):
        """Cria ou atualiza limite mensal para uma categoria."""
        cents=self.validar_valor(valor)
        with self._conn() as c:
            c.execute("""INSERT INTO orcamentos(categoria_id,ano,mes,limite_centavos) VALUES (?,?,?,?)
            ON CONFLICT(categoria_id,ano,mes) DO UPDATE SET limite_centavos=excluded.limite_centavos""",(categoria_id,ano,mes,cents))

    def orcamentos_mes(self,ano,mes):
        """Retorna limites, gasto atual e percentual de utilização."""
        inicio=f"{ano:04d}-{mes:02d}-01"; fim=f"{ano+(mes==12):04d}-{1 if mes==12 else mes+1:02d}-01"
        with self._conn() as c:
            rows=c.execute("""SELECT o.categoria_id,c.nome,o.limite_centavos,
            COALESCE(SUM(l.valor_centavos),0) gasto FROM orcamentos o JOIN categorias c ON c.id=o.categoria_id
            LEFT JOIN lancamentos l ON l.categoria_id=o.categoria_id AND l.tipo='despesa' AND l.data>=? AND l.data<?
            WHERE o.ano=? AND o.mes=? GROUP BY o.id,c.nome,o.limite_centavos ORDER BY c.nome""",(inicio,fim,ano,mes)).fetchall()
        return [dict(r) for r in rows]

    def exportar_csv(self,ano,mes,caminho):
        """Exporta lançamentos mensais para CSV UTF-8 com BOM."""
        itens=self.lancamentos_mes(ano,mes)
        with open(caminho,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f,delimiter=";")
            w.writerow(["Data","Descrição","Categoria","Tipo","Valor (R$)"])
            for x in itens:
                w.writerow([x.data.strftime("%d/%m/%Y"),x.descricao,x.categoria_nome,x.tipo,f"{x.valor_centavos/100:.2f}".replace(".",",")])

    # Quadro Kanban: tarefas ficam salvas no mesmo banco de dados do perfil.
    def tarefas_kanban(self):
        with self._conn() as c:
            rows=c.execute("SELECT id,titulo,descricao,status,criado_em FROM tarefas_kanban ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]

    def adicionar_tarefa(self,titulo,descricao=''):
        titulo=str(titulo).strip(); descricao=str(descricao).strip()
        if not titulo: raise ValueError("Informe um título para a tarefa.")
        with self._conn() as c:
            c.execute("INSERT INTO tarefas_kanban(titulo,descricao) VALUES (?,?)",(titulo,descricao))

    def atualizar_tarefa(self,ident,titulo,descricao):
        titulo=str(titulo).strip(); descricao=str(descricao).strip()
        if not titulo: raise ValueError("Informe um título para a tarefa.")
        with self._conn() as c:
            c.execute("UPDATE tarefas_kanban SET titulo=?,descricao=? WHERE id=?",(titulo,descricao,ident))

    def mover_tarefa(self,ident,status):
        if status not in ("A fazer","Em andamento","Concluído"): raise ValueError("Etapa inválida.")
        with self._conn() as c:
            c.execute("UPDATE tarefas_kanban SET status=? WHERE id=?",(status,ident))

    def remover_tarefa(self,ident):
        with self._conn() as c:
            c.execute("DELETE FROM tarefas_kanban WHERE id=?",(ident,))
