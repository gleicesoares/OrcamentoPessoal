"""Interface desktop com dashboard, lançamentos, categorias e orçamento."""
from datetime import date
import shutil
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QDate,Signal
from PySide6.QtGui import QPainter,QColor,QBrush
from tema import TEMAS,stylesheet
from componentes import card
MESES=["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"]
def moeda(v):
    """Formata centavos em reais."""
    r,c=divmod(abs(int(v)),100); s=f"{r:,}".replace(",",".")+f",{c:02d}"
    return ("-" if v<0 else "")+"R$ "+s

class Grafico(QWidget):
    """Gráfico de barras Qt com categorias e valores."""
    def __init__(self): super().__init__(); self.dados=[]; self.estilo='Barras'; self.setMinimumHeight(230); self.setMouseTracking(True)
    def set_dados(self,dados): self.dados=dados; self.update()
    def mouseMoveEvent(self,event):
        if self.dados:
            largura=max(1,(self.width()-35)//len(self.dados))
            i=max(0,min(len(self.dados)-1,int((event.position().x()-18)//largura)))
            nome,val=self.dados[i]; self.setToolTip(f'{nome}: {moeda(val)}')
        super().mouseMoveEvent(event)
    def paintEvent(self,event):
        """Redesenha barras ao atualizar dados ou tema."""
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); pal=TEMAS[self.window().tema_atual]
        if not self.dados:
            p.setPen(QColor(pal["muted"])); p.drawText(self.rect(),Qt.AlignmentFlag.AlignCenter,"Sem despesas registradas"); return
        maxv=max(v for _,v in self.dados) or 1; base=self.height()-38; largura=max(28,(self.width()-35)//len(self.dados)-(12 if self.estilo=="Barras" else 4))
        for i,(nome,val) in enumerate(self.dados):
            x=18+i*(largura+12); h=int((base-30)*val/maxv); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QBrush(QColor(pal["accent"]))); p.drawRoundedRect(x,base-h,largura,h,5,5)
            p.setPen(QColor(pal["text"])); p.drawText(x-5,base+2,largura+10,28,Qt.AlignmentFlag.AlignHCenter,nome[:10])
            p.setPen(QColor(pal["muted"])); p.drawText(x-10,base-h-18,largura+20,18,Qt.AlignmentFlag.AlignHCenter,moeda(val))

class Principal(QMainWindow):
    """Janela principal do aplicativo."""
    logout_requested = Signal()
    def __init__(self,repo,nome_usuario="Usuário"):
        super().__init__(); self.repo=repo; self.nome_usuario=nome_usuario; self.tema_atual="Midnight Cyan"; hoje=date.today(); self.ano,self.mes=hoje.year,hoje.month
        self.setWindowTitle(f"Orçamento Pessoal Pro — {nome_usuario}"); self.resize(1360,900); self.setMinimumSize(1100,720); self.setStyleSheet(stylesheet(self.tema_atual))
        central=QWidget(); self.setCentralWidget(central); outer=QHBoxLayout(central); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        sidebar=QFrame(); sidebar.setFixedWidth(210); sidebar.setStyleSheet("border-right:1px solid #293650"); sl=QVBoxLayout(sidebar); sl.setContentsMargins(18,24,18,20)
        logo=QLabel("◈  FINANCE"); logo.setStyleSheet("font-size:18px;font-weight:900;letter-spacing:1px"); sl.addWidget(logo); tagline=QLabel("ORÇAMENTO PESSOAL"); tagline.setObjectName("muted"); tagline.setStyleSheet("font-size:10px;letter-spacing:2px"); sl.addWidget(tagline); sl.addSpacing(28)
        sl.addWidget(QLabel("MENU",objectName="muted"))
        for txt,desc in [("▦  Dashboard","dashboard"),("⇄  Lançamentos","lancamentos"),("◷  Orçamentos","orcamentos"),("⚙  Categorias","categorias"),("▤  Quadro Kanban","kanban")]:
            b=QPushButton(txt); b.setMinimumHeight(36); b.setMaximumHeight(40); b.clicked.connect(lambda checked=False,p=desc:self.ir_para(p)); sl.addWidget(b)
        sl.addStretch(); sl.addWidget(QLabel("APARÊNCIA",objectName="muted")); self.tema=QComboBox(); self.tema.addItems(TEMAS); self.tema.currentTextChanged.connect(self.mudar_tema); sl.addWidget(self.tema)
        backup_btn=QPushButton("↓  Criar backup"); backup_btn.clicked.connect(self.backup); sl.addWidget(backup_btn)
        restore_btn=QPushButton("↑  Restaurar backup"); restore_btn.clicked.connect(self.restaurar); sl.addWidget(restore_btn)
        sl.addSpacing(12)
        logout_btn=QPushButton("↪  Sair da conta"); logout_btn.setObjectName("danger"); logout_btn.clicked.connect(self.sair_da_conta); sl.addWidget(logout_btn)
        footer=QLabel("SQLite local  •  PySide6"); footer.setObjectName("muted"); sl.addWidget(footer); outer.addWidget(sidebar)
        self.stack=QStackedWidget(); outer.addWidget(self.stack,1)
        self.dashboard=self.criar_dashboard(); self.lancamentos=self.criar_lancamentos(); self.orcamentos=self.criar_orcamentos(); self.categorias_page=self.criar_categorias(); self.kanban_page=self.criar_kanban()
        for page in [self.dashboard,self.lancamentos,self.orcamentos,self.categorias_page,self.kanban_page]: self.stack.addWidget(page)
        self.atualizar()

    def pagina_base(self,titulo,sub):
        """Cria cabeçalho e layout de uma página."""
        w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(28,25,28,25); l.setSpacing(16)
        h=QLabel(titulo); h.setObjectName("heading"); s=QLabel(sub); s.setObjectName("muted"); l.addWidget(h); l.addWidget(s); return w,l

    def criar_dashboard(self):
        """Monta página principal com KPIs, gráfico e tabela."""
        w,l=self.pagina_base("Dashboard",f"Olá, {self.nome_usuario}! Visão geral do seu dinheiro e hábitos financeiros.")
        nav=QHBoxLayout(); self.mes_label=QLabel(); self.mes_label.setObjectName("title"); nav.addWidget(self.mes_label); nav.addStretch()
        prev=QPushButton("‹ Mês anterior"); nxt=QPushButton("Próximo mês ›"); prev.clicked.connect(lambda:self.navegar(-1)); nxt.clicked.connect(lambda:self.navegar(1)); nav.addWidget(prev); nav.addWidget(nxt); l.addLayout(nav)
        self.cards=QHBoxLayout(); l.addLayout(self.cards)
        chartbar=QHBoxLayout(); chartbar.addWidget(QLabel("Visualização")); self.chart_mode=QComboBox(); self.chart_mode.addItems(["Barras","Compacto"]); self.chart_mode.currentTextChanged.connect(self.mudar_grafico); chartbar.addWidget(self.chart_mode); chartbar.addStretch(); l.addLayout(chartbar)
        panel=QFrame(); panel.setObjectName("panel"); pl=QVBoxLayout(panel); pl.addWidget(QLabel("Despesas por categoria",objectName="title")); self.grafico=Grafico(); pl.addWidget(self.grafico); l.addWidget(panel)
        l.addWidget(QLabel("Últimas movimentações",objectName="title")); self.tabela_dash=QTableWidget(0,4); self.tabela_dash.setHorizontalHeaderLabels(["Data","Descrição","Categoria","Valor"]); self.preparar_tabela(self.tabela_dash); l.addWidget(self.tabela_dash,1)
        return w

    def preparar_tabela(self,t):
        """Configura tabelas com colunas adaptáveis e conteúdo sem cortes.

        As colunas de texto ocupam o espaço livre; as colunas curtas acompanham
        o conteúdo. A coluna de ações recebe espaço mínimo para seus controles.
        """
        header=t.horizontalHeader()
        header.setMinimumSectionSize(72)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        t.verticalHeader().hide()
        t.verticalHeader().setDefaultSectionSize(40)
        t.setAlternatingRowColors(True)
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.setWordWrap(False)
        t.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)

    def criar_lancamentos(self):
        """Monta formulário e tabela de lançamentos com edição."""
        w,l=self.pagina_base("Lançamentos","Registre, filtre, edite ou remova suas movimentações.")
        form=QFrame(); form.setObjectName("panel"); f=QFormLayout(form); self.desc=QLineEdit(); self.desc.setPlaceholderText("Ex.: mercado, salário, aluguel"); self.valor=QLineEdit(); self.valor.setPlaceholderText("1.234,50"); self.tipo=QComboBox(); self.tipo.addItem("Despesa","despesa"); self.tipo.addItem("Receita","receita"); self.tipo.currentIndexChanged.connect(self.carregar_categorias); self.cat=QComboBox(); self.data=QDateEdit(QDate.currentDate()); self.data.setCalendarPopup(True); self.data.setDisplayFormat("dd/MM/yyyy")
        f.addRow("Descrição",self.desc); f.addRow("Valor (R$)",self.valor); f.addRow("Tipo",self.tipo); f.addRow("Categoria",self.cat); f.addRow("Data",self.data)
        actions=QHBoxLayout(); self.btn_salvar=QPushButton("＋ Registrar lançamento"); self.btn_salvar.setObjectName("primary"); self.btn_salvar.clicked.connect(self.salvar); self.btn_cancelar=QPushButton("Cancelar edição"); self.btn_cancelar.clicked.connect(self.limpar_form); self.btn_cancelar.hide(); actions.addWidget(self.btn_salvar); actions.addWidget(self.btn_cancelar); f.addRow(actions); l.addWidget(form)
        filterbar=QHBoxLayout(); self.filtro=QComboBox(); self.filtro.addItems(["Todos","Receitas","Despesas"]); self.filtro.currentTextChanged.connect(self.atualizar_tabela); filterbar.addWidget(QLabel("Filtro")); filterbar.addWidget(self.filtro); filterbar.addStretch(); export=QPushButton("Exportar CSV"); export.clicked.connect(self.exportar); filterbar.addWidget(export)
        pdf=QPushButton("Relatório PDF"); pdf.clicked.connect(self.exportar_pdf); filterbar.addWidget(pdf); l.addLayout(filterbar)
        self.tabela=QTableWidget(0,6); self.tabela.setHorizontalHeaderLabels(["Data","Descrição","Categoria","Tipo","Valor","Ações"]); self.preparar_tabela(self.tabela)
        header=self.tabela.horizontalHeader()
        header.setSectionResizeMode(0,QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1,QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2,QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3,QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4,QHeaderView.ResizeMode.ResizeToContents)
        # A coluna Ações segue o mesmo padrão das demais colunas: cabeçalho
        # centralizado, célula sem moldura extra e largura calculada pelo conteúdo.
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setSectionResizeMode(5,QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.setColumnWidth(0,105)
        self.tabela.setColumnWidth(3,100)
        self.tabela.setColumnWidth(4,130)
        self.tabela.setColumnWidth(5,160)
        self.tabela.setMinimumWidth(760)
        l.addWidget(self.tabela,1); self.editando=None; self.carregar_categorias(); return w

    def criar_orcamentos(self):
        """Página para definir limites por categoria e consultar utilização."""
        w,l=self.pagina_base("Orçamentos","Planeje limites mensais e acompanhe quando uma categoria se aproxima do teto.")
        form=QFrame(); form.setObjectName("panel"); f=QFormLayout(form); self.orc_cat=QComboBox(); self.orc_ano=QSpinBox(); self.orc_ano.setRange(2000,2100); self.orc_ano.setValue(self.ano); self.orc_mes=QComboBox()
        for i,n in enumerate(MESES,1): self.orc_mes.addItem(n,i)
        self.orc_mes.setCurrentIndex(self.mes-1); self.orc_valor=QLineEdit(); self.orc_valor.setPlaceholderText("Ex.: 800,00"); save=QPushButton("Salvar limite"); save.setObjectName("primary"); save.clicked.connect(self.salvar_orcamento)
        f.addRow("Categoria de despesa",self.orc_cat); f.addRow("Ano",self.orc_ano); f.addRow("Mês",self.orc_mes); f.addRow("Limite (R$)",self.orc_valor); f.addRow(save); l.addWidget(form)
        l.addWidget(QLabel("Acompanhamento dos limites",objectName="title")); self.orc_lista=QVBoxLayout(); l.addLayout(self.orc_lista); l.addStretch(); self.carregar_orc_categorias(); return w

    def criar_categorias(self):
        """Página de gestão de categorias."""
        w,l=self.pagina_base("Categorias","Organize suas movimentações por grupos de receita e despesa.")
        row=QHBoxLayout(); self.cat_nome=QLineEdit(); self.cat_nome.setPlaceholderText("Nome da nova categoria"); self.cat_tipo=QComboBox(); self.cat_tipo.addItem("Despesa","despesa"); self.cat_tipo.addItem("Receita","receita"); add=QPushButton("Adicionar categoria"); add.setObjectName("primary"); add.clicked.connect(self.nova_categoria); row.addWidget(self.cat_nome,2); row.addWidget(self.cat_tipo); row.addWidget(add); l.addLayout(row)
        self.cat_table=QTableWidget(0,3); self.cat_table.setHorizontalHeaderLabels(["Categoria","Tipo","Ação"]); self.preparar_tabela(self.cat_table); self.cat_table.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch); l.addWidget(self.cat_table,1); return w

    def criar_kanban(self):
        """Quadro visual para organizar tarefas pessoais e financeiras."""
        w,l=self.pagina_base("Quadro Kanban","Organize seus objetivos financeiros em etapas e acompanhe seu progresso.")
        form=QFrame(); form.setObjectName("panel"); row=QHBoxLayout(form); row.setContentsMargins(16,14,16,14)
        self.kanban_titulo=QLineEdit(); self.kanban_titulo.setPlaceholderText("Ex.: Revisar despesas do mês")
        self.kanban_desc=QLineEdit(); self.kanban_desc.setPlaceholderText("Detalhes ou observações (opcional)")
        add=QPushButton("＋ Adicionar tarefa"); add.setObjectName("primary"); add.clicked.connect(self.adicionar_tarefa_kanban)
        row.addWidget(self.kanban_titulo,2); row.addWidget(self.kanban_desc,3); row.addWidget(add); l.addWidget(form)
        info=QHBoxLayout(); info.addWidget(QLabel("PLANEJE  ·  EXECUTE  ·  CONCLUA",objectName="muted")); info.addStretch()
        self.kanban_resumo=QLabel(); self.kanban_resumo.setObjectName("muted"); info.addWidget(self.kanban_resumo); l.addLayout(info)
        board=QHBoxLayout(); board.setSpacing(14); self.kanban_colunas={}
        for status,emoji in [("A fazer","◷"),("Em andamento","↗"),("Concluído","✓")]:
            panel=QFrame(); panel.setObjectName("panel"); panel.setMinimumWidth(210); panel.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
            col=QVBoxLayout(panel); col.setContentsMargins(13,14,13,13); col.setSpacing(10)
            head=QHBoxLayout(); title=QLabel(f"{emoji}  {status}",objectName="title"); count=QLabel("0"); count.setObjectName("muted"); head.addWidget(title); head.addStretch(); head.addWidget(count); col.addLayout(head)
            line=QFrame(); line.setFixedHeight(3); line.setStyleSheet(f"background:{TEMAS[self.tema_atual]['accent']};border:0;border-radius:2px"); col.addWidget(line)
            content=QVBoxLayout(); content.setSpacing(9); col.addLayout(content); col.addStretch()
            self.kanban_colunas[status]=(content,count)
            board.addWidget(panel,1)
        l.addLayout(board,1)
        return w

    def adicionar_tarefa_kanban(self):
        try:
            self.repo.adicionar_tarefa(self.kanban_titulo.text(),self.kanban_desc.text())
            self.kanban_titulo.clear(); self.kanban_desc.clear(); self.atualizar_kanban()
        except Exception as e: QMessageBox.warning(self,"Kanban",str(e))

    def editar_tarefa_kanban(self,ident,titulo,descricao):
        novo,ok=QInputDialog.getText(self,"Editar tarefa","Título:",text=titulo)
        if not ok: return
        detalhe,ok=QInputDialog.getMultiLineText(self,"Detalhes da tarefa","Descrição:",descricao)
        if not ok: return
        try: self.repo.atualizar_tarefa(ident,novo,detalhe); self.atualizar_kanban()
        except Exception as e: QMessageBox.warning(self,"Kanban",str(e))

    def atualizar_kanban(self):
        if not hasattr(self,"kanban_colunas"): return
        tarefas=self.repo.tarefas_kanban(); total=len(tarefas); concluidas=sum(t["status"]=="Concluído" for t in tarefas)
        self.kanban_resumo.setText(f"{concluidas} de {total} tarefas concluídas")
        for status,(layout,count) in self.kanban_colunas.items():
            while layout.count():
                item=layout.takeAt(0)
                if item.widget(): item.widget().deleteLater()
            itens=[t for t in tarefas if t["status"]==status]; count.setText(str(len(itens)))
            for tarefa in itens:
                card_widget=QFrame(); card_widget.setObjectName("panel"); card_widget.setStyleSheet("QFrame#panel { border-radius:10px; }")
                box=QVBoxLayout(card_widget); box.setContentsMargins(11,10,11,10); box.setSpacing(7)
                title=QLabel(tarefa["titulo"]); title.setWordWrap(True); title.setStyleSheet("font-weight:700;font-size:13px"); box.addWidget(title)
                if tarefa["descricao"]:
                    desc=QLabel(tarefa["descricao"]); desc.setWordWrap(True); desc.setObjectName("muted"); box.addWidget(desc)
                actions=QHBoxLayout(); edit=QPushButton("Editar"); edit.clicked.connect(lambda checked=False,t=tarefa:self.editar_tarefa_kanban(t["id"],t["titulo"],t["descricao"]))
                delete=QPushButton("Excluir"); delete.setObjectName("danger"); delete.clicked.connect(lambda checked=False,i=tarefa["id"]:self.excluir_tarefa_kanban(i))
                actions.addWidget(edit); actions.addWidget(delete); box.addLayout(actions)
                move=QComboBox(); move.addItems(["Mover para…","A fazer","Em andamento","Concluído"]); move.setCurrentIndex(0)
                move.currentTextChanged.connect(lambda value,i=tarefa["id"]:self.mover_tarefa_kanban(i,value) if value!="Mover para…" else None)
                box.addWidget(move); layout.addWidget(card_widget)
            layout.addStretch()

    def mover_tarefa_kanban(self,ident,status):
        try: self.repo.mover_tarefa(ident,status); self.atualizar_kanban()
        except Exception as e: QMessageBox.warning(self,"Kanban",str(e))

    def excluir_tarefa_kanban(self,ident):
        if QMessageBox.question(self,"Excluir tarefa","Deseja excluir esta tarefa?")==QMessageBox.StandardButton.Yes:
            self.repo.remover_tarefa(ident); self.atualizar_kanban()

    def ir_para(self,pagina):
        """Muda de página pela navegação lateral e atualiza os dados."""
        mapa={"dashboard":0,"lancamentos":1,"orcamentos":2,"categorias":3,"kanban":4}; self.stack.setCurrentIndex(mapa[pagina]); self.atualizar()

    def mudar_tema(self,nome):
        """Aplica tema instantaneamente a toda a interface."""
        self.tema_atual=nome; self.setStyleSheet(stylesheet(nome)); self.grafico.update()

    def navegar(self,delta):
        """Navega meses com virada correta de ano."""
        n=self.ano*12+self.mes-1+delta; self.ano,self.mes=n//12,n%12+1; self.atualizar()

    def carregar_categorias(self):
        """Atualiza opções conforme receita ou despesa."""
        self.cat.clear()
        for c in self.repo.categorias(self.tipo.currentData()): self.cat.addItem(c.nome,c.id)

    def salvar(self):
        """Cria ou atualiza lançamento conforme estado de edição."""
        try:
            args=(self.desc.text(),self.valor.text(),self.data.date().toString("yyyy-MM-dd"),self.tipo.currentData(),self.cat.currentData())
            if self.editando: self.repo.editar_lancamento(self.editando,*args)
            else: self.repo.adicionar_lancamento(*args)
            self.limpar_form(); self.atualizar()
        except Exception as e: QMessageBox.warning(self,"Validação",str(e))

    def limpar_form(self):
        """Limpa formulário e encerra modo de edição."""
        self.editando=None; self.desc.clear(); self.valor.clear(); self.data.setDate(QDate.currentDate()); self.btn_salvar.setText("＋ Registrar lançamento"); self.btn_cancelar.hide()

    def editar(self,ident):
        """Carrega lançamento selecionado no formulário."""
        item=next((x for x in self.repo.lancamentos_mes(self.ano,self.mes) if x.id==ident),None)
        if not item: return
        self.editando=ident; self.desc.setText(item.descricao); self.valor.setText(f"{item.valor_centavos/100:.2f}".replace(".",",")); self.tipo.setCurrentIndex(0 if item.tipo=="despesa" else 1); self.carregar_categorias(); idx=self.cat.findData(item.categoria_id); self.cat.setCurrentIndex(idx); self.data.setDate(QDate(item.data.year,item.data.month,item.data.day)); self.btn_salvar.setText("Salvar alterações"); self.btn_cancelar.show(); self.stack.setCurrentIndex(1)

    def excluir(self,ident):
        """Solicita confirmação e remove lançamento."""
        if QMessageBox.question(self,"Excluir lançamento","Deseja excluir esta movimentação?")==QMessageBox.StandardButton.Yes: self.repo.remover_lancamento(ident); self.atualizar()

    def atualizar_tabela(self):
        """Preenche tabela filtrada e botões de ação."""
        if not hasattr(self,"tabela"): return
        items=self.repo.lancamentos_mes(self.ano,self.mes); filt=self.filtro.currentText()
        if filt=="Receitas": items=[x for x in items if x.tipo=="receita"]
        if filt=="Despesas": items=[x for x in items if x.tipo=="despesa"]
        self.tabela.setRowCount(len(items))
        for i,x in enumerate(items):
            vals=[x.data.strftime("%d/%m/%Y"),x.descricao,x.categoria_nome,x.tipo.capitalize(),moeda(x.valor_centavos if x.tipo=="receita" else -x.valor_centavos)]
            for j,v in enumerate(vals): self.tabela.setItem(i,j,QTableWidgetItem(v))
            # Área de ações com largura reservada e botões sem texto cortado.
            actions=QWidget()
            al=QHBoxLayout(actions)
            al.setContentsMargins(2,0,2,0)
            al.setSpacing(10)
            al.setAlignment(Qt.AlignmentFlag.AlignCenter)
            e=QPushButton("Editar")
            d=QPushButton("Excluir")
            # Controles discretos, com aparência de conteúdo da célula, iguais
            # visualmente às colunas Tipo e Valor (sem caixas/bordas extras).
            for button in (e,d):
                button.setFixedSize(62,28)
                button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
                button.setFlat(True)
                button.setToolTip(button.text())
                button.setStyleSheet("QPushButton { background: transparent; border: 0; border-radius: 0; padding: 0; min-height: 24px; max-height: 28px; font-weight: 600; } QPushButton:hover { background: rgba(128, 145, 180, 35); border: 0; }")
            d.setObjectName("danger")
            e.clicked.connect(lambda checked=False,ident=x.id:self.editar(ident))
            d.clicked.connect(lambda checked=False,ident=x.id:self.excluir(ident))
            al.addWidget(e)
            al.addWidget(d)
            self.tabela.setCellWidget(i,5,actions)
            self.tabela.setRowHeight(i,40)

    def exportar(self):
        """Exporta o mês selecionado para CSV."""
        caminho,_=QFileDialog.getSaveFileName(self,"Exportar movimentações","lancamentos.csv","CSV (*.csv)")
        if caminho:
            try: self.repo.exportar_csv(self.ano,self.mes,caminho); QMessageBox.information(self,"Exportação","CSV exportado com sucesso.")
            except Exception as e: QMessageBox.warning(self,"Exportação",str(e))

    def nova_categoria(self):
        """Valida e adiciona categoria na tela de gestão."""
        try: self.repo.adicionar_categoria(self.cat_nome.text(),self.cat_tipo.currentData()); self.cat_nome.clear(); self.atualizar()
        except Exception as e: QMessageBox.warning(self,"Categoria",str(e))

    def excluir_categoria(self,ident):
        """Tenta excluir categoria com validação do repositório."""
        if QMessageBox.question(self,"Excluir categoria","Deseja excluir esta categoria?")==QMessageBox.StandardButton.Yes:
            try: self.repo.remover_categoria(ident); self.atualizar()
            except Exception as e: QMessageBox.warning(self,"Categoria",str(e))

    def carregar_orc_categorias(self):
        """Lista categorias de despesa no formulário de orçamento."""
        self.orc_cat.clear()
        for c in self.repo.categorias("despesa"): self.orc_cat.addItem(c.nome,c.id)

    def salvar_orcamento(self):
        """Salva limite de orçamento mensal."""
        try: self.repo.salvar_orcamento(self.orc_cat.currentData(),self.orc_ano.value(),self.orc_mes.currentData(),self.orc_valor.text()); self.orc_valor.clear(); self.atualizar_orcamentos()
        except Exception as e: QMessageBox.warning(self,"Orçamento",str(e))

    def atualizar_orcamentos(self):
        """Mostra barras de progresso e alerta de limite excedido."""
        while self.orc_lista.count():
            item=self.orc_lista.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        for o in self.repo.orcamentos_mes(self.ano,self.mes):
            box=QFrame(); box.setObjectName("panel"); lay=QVBoxLayout(box); header=QHBoxLayout(); header.addWidget(QLabel(o["nome"])); header.addStretch(); header.addWidget(QLabel(f'{moeda(o["gasto"])} / {moeda(o["limite_centavos"])}')); lay.addLayout(header)
            bar=QProgressBar(); pct=int(o["gasto"]*100/o["limite_centavos"]) if o["limite_centavos"] else 0; bar.setRange(0,100); bar.setValue(min(100,pct)); bar.setFormat(f"{pct}% utilizado"); lay.addWidget(bar)
            if pct>=100: alert=QLabel("⚠ Limite ultrapassado"); alert.setStyleSheet(f"color:{TEMAS[self.tema_atual]['bad']};font-weight:700"); lay.addWidget(alert)
            elif pct>=80: alert=QLabel("Atenção: orçamento próximo do limite"); alert.setStyleSheet(f"color:{TEMAS[self.tema_atual]['accent']};font-weight:700"); lay.addWidget(alert)
            self.orc_lista.addWidget(box)

    def atualizar_categorias(self):
        """Lista categorias com ação de exclusão."""
        cs=self.repo.categorias(); self.cat_table.setRowCount(len(cs))
        for i,c in enumerate(cs):
            self.cat_table.setItem(i,0,QTableWidgetItem(c.nome)); self.cat_table.setItem(i,1,QTableWidgetItem("Receita" if c.tipo=="receita" else "Despesa"))
            acao=QWidget(); al=QHBoxLayout(acao); al.setContentsMargins(0,0,0,0); al.setSpacing(0); al.setAlignment(Qt.AlignmentFlag.AlignCenter)
            b=QPushButton("Excluir"); b.setFixedSize(62,28); b.setObjectName("danger"); b.setFlat(True); b.setStyleSheet("QPushButton { background: transparent; border: 0; border-radius: 0; padding: 0; min-height: 24px; max-height: 28px; font-weight: 600; } QPushButton:hover { background: rgba(128, 145, 180, 35); border: 0; }")
            b.setStyleSheet("QPushButton#danger { background: transparent; border: none; padding: 0; } QPushButton#danger:hover { background: transparent; text-decoration: underline; }")
            b.clicked.connect(lambda checked=False,ident=c.id:self.excluir_categoria(ident)); al.addWidget(b); self.cat_table.setCellWidget(i,2,acao)

    def backup(self):
        """Copia o banco de dados para um local escolhido pelo usuário."""
        caminho,_=QFileDialog.getSaveFileName(self,"Criar backup","backup_orcamento.db","Banco SQLite (*.db)")
        if caminho:
            try:
                shutil.copy2(self.repo.caminho, caminho)
                QMessageBox.information(self,"Backup","Backup criado com sucesso.")
            except Exception as e: QMessageBox.warning(self,"Backup",str(e))

    def restaurar(self):
        """Substitui o banco atual por um backup escolhido pelo usuário."""
        caminho,_=QFileDialog.getOpenFileName(self,"Restaurar backup","","Banco SQLite (*.db)")
        if caminho and QMessageBox.question(self,"Restaurar backup","Isso substituirá os dados atuais. Continuar?")==QMessageBox.StandardButton.Yes:
            try:
                shutil.copy2(caminho, self.repo.caminho)
                self.atualizar()
                QMessageBox.information(self,"Restaurar backup","Backup restaurado com sucesso.")
            except Exception as e: QMessageBox.warning(self,"Restaurar backup",str(e))

    def exportar_pdf(self):
        """Relatório PDF ainda não implementado."""
        QMessageBox.information(self,"Relatório PDF","Função ainda não implementada.")

    def atualizar_dashboard(self):
        """Atualiza indicadores e gráficos do dashboard."""
        self.mes_label.setText(f"{MESES[self.mes-1]} de {self.ano}"); r,d,s=self.repo.resumo_mes(self.ano,self.mes); pal=TEMAS[self.tema_atual]
        while self.cards.count():
            it=self.cards.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        for t,v,n,c in [("Receitas",moeda(r),"Entradas no mês",pal["good"]),("Despesas",moeda(d),"Saídas no mês",pal["bad"]),("Saldo",moeda(s),"Receita menos despesa",pal["bad"] if s<0 else pal["accent"])]: self.cards.addWidget(card(t,v,n,c))
        self.grafico.set_dados(self.repo.despesas_categoria(self.ano,self.mes)); itens=self.repo.lancamentos_mes(self.ano,self.mes)[:8]; self.tabela_dash.setRowCount(len(itens))
        for i,x in enumerate(itens):
            vals=[x.data.strftime("%d/%m/%Y"),x.descricao,x.categoria_nome,moeda(x.valor_centavos if x.tipo=="receita" else -x.valor_centavos)]
            for j,v in enumerate(vals): self.tabela_dash.setItem(i,j,QTableWidgetItem(v))

    def mudar_grafico(self,modo):
        """Alterna densidade das barras e redesenha o gráfico."""
        self.grafico.estilo=modo; self.grafico.update()

    def atualizar(self):
        """Atualiza os conteúdos de todas as páginas."""
        self.atualizar_dashboard(); self.atualizar_tabela(); self.atualizar_orcamentos(); self.atualizar_categorias()
        if hasattr(self,"kanban_colunas"): self.atualizar_kanban()

    def sair_da_conta(self):
        """Pede confirmação e solicita retorno à tela de login sem apagar dados."""
        resposta = QMessageBox.question(
            self, "Sair da conta",
            "Deseja sair da conta atual? Seus dados financeiros serão mantidos.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if resposta == QMessageBox.StandardButton.Yes:
            self._logout_em_andamento = True
            self.logout_requested.emit()
            self.close()

    def closeEvent(self, event):
        """Encerra o aplicativo ao fechar a janela, exceto durante logout."""
        if not getattr(self, "_logout_em_andamento", False):
            QApplication.instance().quit()
        event.accept()
