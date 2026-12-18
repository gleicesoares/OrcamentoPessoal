# Orçamento Pessoal Pro — PySide6
Aplicativo desktop financeiro com interface de menu lateral, páginas separadas, SQLite e personalização.

## Funcionalidades
- Dashboard com indicadores de receita, despesa e saldo; gráfico por categoria e últimos lançamentos.
- Lançamentos com cadastro, edição, exclusão confirmada, filtros e exportação CSV.
- Categorias personalizadas, sem duplicidade e protegidas quando possuem lançamentos.
- Orçamentos mensais por categoria, barra de progresso e alertas ao chegar a 80% ou ultrapassar 100%.
- Sete temas instantâneos: Midnight Cyan, Ocean Blue, Purple Night, Forest, Rose, Light e Sand.
- Valores em centavos inteiros, validação de moeda brasileira e SQL parametrizado.
- Banco SQLite local persistente e testes automatizados.

## Instalação
Python 3.10+:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
## Executar
```bash
python main.py
```
## Testar
```bash
python -m pytest
```
O banco `orcamento.db` é criado automaticamente. Não inclua o banco de teste no ZIP de entrega.

## Estrutura
- `main.py`: ponto de entrada.
- `banco.py`: conexão e esquema SQLite.
- `modelos.py`: modelos de dados.
- `repositorio.py`: validações, consultas e regras.
- `tema.py`: paletas e estilos.
- `componentes.py`: cartões reutilizáveis.
- `telas/principal.py`: interface Qt com navegação e páginas.
- `tests/`: testes automatizados.


## Novidade: login e perfis
- Tela de login e criação de conta por e-mail.
- Senhas armazenadas com PBKDF2-HMAC-SHA256, salt aleatório e comparação segura.
- Cada usuário tem seu próprio arquivo SQLite em `perfis/perfil_ID.db`, mantendo lançamentos e orçamentos separados.
- O banco de autenticação fica em `usuarios.db`.
- Dashboard identifica o usuário conectado e gráfico tem tooltip ao passar o mouse e controle de visualização.

**Observação:** este é um aplicativo desktop local. O login protege os perfis dentro do uso normal do programa, mas não substitui criptografia de disco, backup seguro ou proteção contra alguém que tenha acesso direto aos arquivos SQLite.


## Recursos avançados adicionados
- Backup manual do perfil via SQLite Backup API e restauração com verificação de integridade.
- Recuperação de senha por código único apresentado ao criar conta (guarde-o; não há envio por e-mail).
- Relatório mensal PDF com resumo, despesas por categoria e tabela de lançamentos.
- Gráfico Qt com tooltip e seletor de apresentação.
- Build Windows com PyInstaller usando `build_windows.bat` ou `OrcamentoPessoalPro.spec`.

## Gerar executável Windows
No Windows, execute `build_windows.bat`. O PyInstaller produzirá a pasta `dist/OrcamentoPessoalPro/` com o executável.
O banco de usuários e os bancos de perfil são criados no diretório do programa por padrão. Para instalação em `Program Files`, configure uma pasta de dados gravável pelo usuário (por exemplo `%LOCALAPPDATA%`) antes de distribuir comercialmente.


## Ícone integrado
- `orcamento_pessoal_pro_icon.ico`: ícone multi-resolução para a janela e executável Windows.
- `orcamento_pessoal_pro_icon.png`: versão de alta resolução para materiais e interfaces.
- `main.py` carrega o ícone da janela automaticamente.
- `build_windows.bat` e `OrcamentoPessoalPro.spec` incluem o ícone ao empacotar.

## Quadro Kanban
A versão inclui um quadro Kanban integrado ao banco de dados de cada perfil,
com colunas **A fazer**, **Em andamento** e **Concluído**. É possível criar,
editar, mover e excluir tarefas; os cartões permanecem salvos entre sessões.
