Português | [English](README.md)

# guarda-de-resultado

Avisa quando uma tarefa automática está parada olhando o número de resultado dela, e não se o processo está vivo.

Nasceu de uma falha real: um robô aparecia como "rodando" havia 24 horas sem produzir nada. O alarme olhava a hora de modificação do arquivo, e o robô reescrevia esse arquivo a cada falha, então o alarme nunca disparava. A solução é vigiar um número que só sobe quando o trabalho acontece de verdade.

## O que faz

- Lê um número de resultado (uma contagem num arquivo, ou a saída de um comando) e guarda com a hora em que ele subiu pela última vez.
- Número subindo: sai com código 0 e mostra o ritmo medido por hora.
- Número igual ou menor por `--max-idle` minutos: sai com código 1 (parado). `--on-stall "cmd"` roda um comando nessa hora (reiniciar, avisar).
- Contador ilegível: sai com código 2.
- Arquivo reescrito com o mesmo número é só pulso, e conta como parado.

Python 3.9+, só biblioteca padrão. Não usa a internet.

## Instalar e usar

```
git clone https://github.com/lucianatimnordeste-gif/guarda-de-resultado
cd guarda-de-resultado
python guarda_de_resultado.py check --state state.json --counter-file feitos.txt --max-idle 30
python guarda_de_resultado.py check --state state.json --counter-cmd "wc -l < saida.log" --max-idle 30
```

Rode no cron ou no Agendador de Tarefas a cada poucos minutos.

## Usar com o Claude

A skill está pronta em um arquivo: `guarda-de-resultado-skill.zip`, na raiz deste repositório.

- **Claude no navegador ou app de computador:** Customize > Skills > + Add e envie o ZIP. "Code execution and file creation" precisa estar ligado em Settings > Capabilities.
- **Claude Code:** descompacte e ponha a pasta `guarda-de-resultado` dentro de `~/.claude/skills/`.

Depois diga ao agente: "confira se esta tarefa está mesmo produzindo resultado". Esta configuração é só uma vez.

## Testar

```
pip install pytest
python -m pytest tests
```

Licença MIT.
