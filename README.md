# Robô Unicampo

Automação desktop desenvolvida em Python para sincronizar vistorias do VEX com o TotalTrac, automatizando inclusões e remoções de placas no espelhamento de veículos.

## Objetivo

O projeto foi criado para reduzir trabalho manual em processos logísticos, consultando vistorias pendentes no VEX e executando automaticamente as ações correspondentes no TotalTrac.

## Funcionalidades

- Consulta vistorias pendentes na API do VEX.
- Filtra registros por data de corte.
- Identifica vistorias vinculadas ao cliente Unicampo.
- Adiciona placas em casos de entrega.
- Remove placas em casos de coleta.
- Marca vistorias como exportadas após o processamento.
- Interface desktop simples com Tkinter.
- Logs em tempo real durante a execução.

## Tecnologias utilizadas

- Python
- Tkinter
- Selenium
- Requests
- python-dotenv

## Estrutura do projeto

```txt
robo-unicampo/
├── app.py
├── README.md
├── requirements.txt
├── .env.example
└── .gitignore
```

## Como executar

Clone o repositório:

```bash
git clone https://github.com/jrossidev/robo-unicampo.git
```

Acesse a pasta:

```bash
cd robo-unicampo
```

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows:

```bash
.venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Crie o arquivo `.env` com base no `.env.example`:

```bash
copy .env.example .env
```

Preencha o `.env` com seus dados reais:

```env
TOTALTRAC_LOGIN=seu_login_totaltrac
TOTALTRAC_SENHA=sua_senha_totaltrac
VEX_API_KEY=sua_chave_api_vex
VEX_UUID=uuid_da_empresa_vex
```

Execute o projeto:

```bash
python app.py
```

## Segurança

Este projeto utiliza variáveis de ambiente para proteger credenciais. O arquivo `.env` não deve ser enviado para o GitHub.

## Observação

A automação depende da estrutura visual do TotalTrac e da disponibilidade da API do VEX. Caso alguma tela, botão ou campo seja alterado nos sistemas externos, pode ser necessário ajustar os seletores do Selenium.

## Autor

Desenvolvido por [João Rossi](https://github.com/jrossidev).
