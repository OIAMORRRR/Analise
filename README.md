# Gerenciador de Operações de Métodos de Apostas

Este projeto fornece uma ferramenta de linha de comando para armazenar e consultar operações de métodos de apostas, além de uma calculadora de dutching.

## Requisitos

- Python 3.11 ou superior.

## Instalação

1. Crie e ative um ambiente virtual (opcional):
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
2. Não há dependências externas. Basta utilizar o Python instalado no sistema.

## Uso

Execute os comandos a partir do diretório raiz do projeto.

### Cadastrar uma operação

```bash
python -m src.main add "Operação A" "Método X" 1000 3 1500 300 --notes "Observações opcionais"
```

### Listar operações

```bash
python -m src.main list
```

### Calculadora de dutching

Distribuir um investimento de R$ 200,00 entre três seleções:

```bash
python -m src.main dutching 2.1 3.5 4.0 --total-stake 200
```

Garantir um lucro de R$ 150,00 entre três seleções:

```bash
python -m src.main dutching 2.1 3.5 4.0 --target-profit 150
```

## Estrutura dos dados

As operações cadastradas são armazenadas no arquivo `data/operations.json`.