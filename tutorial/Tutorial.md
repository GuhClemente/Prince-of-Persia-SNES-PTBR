# Como traduzir um jogo de Super Nintendo

**Estudo de caso: Prince of Persia em português do Brasil**

Tradução por @GuhClemente

Este tutorial mostra o caminho inteiro, do cartucho em inglês ao jogo em português, com os scripts que fizeram o trabalho. Os endereços e os exemplos são reais.

![Antes e depois](imagens/01_antes_e_depois.png)

## 1. O que você vai fazer

| Parte | Onde fica no cartucho |
|---|---|
| Textos da abertura e do final | banco 03 |
| Créditos | banco 03 |
| Menus | banco 00 |
| Senha, opções, recordes e treino | banco 02 |
| Avisos durante o jogo | banco 01 |
| Letras com acento | fonte no arquivo, posição `20114` |
| Tela de título | imagem comprimida, número 07 |

O caminho, com o programa de cada etapa:

1. **Conferir** o jogo: `prepara.py`
2. **Achar** os textos: `textos.py`
3. **Entender** quem usa cada texto: `dis.py`
4. **Traduzir, desenhar e fechar**: `monta.py`
5. **Testar**: `roda.py`, `fases.py`

> Este tutorial cobre textos, letras e telas. A dublagem não faz parte dele.

### O que você precisa saber

- Usar o terminal e rodar um programa em Python.
- Ler números em hexadecimal.
- Um pouco de Assembly ajuda na parte 8, mas não é preciso para o resto.

### O que você precisa ter

- Python 3.10 ou mais novo.
- A **sua** cópia do jogo, versão americana (USA). Ela não vem no pacote.
- Para os testes, o motor de Super Nintendo que vem no [Karamelo](https://karamelo-emu.com).

```
pip install -r requirements.txt
```

## 2. Duas regras antes de começar

1. **Nunca altere o original.** Copie o jogo para `original/usa.sfc`. Os scripts leem esse arquivo e gravam o resultado em outro lugar.
2. **Não publique o jogo.** Compartilhe um patch, os scripts e as explicações. O jogo pertence aos donos dele.

Confira se a sua cópia é a mesma deste tutorial:

```
python ferramentas/prepara.py
```

## 3. Como o cartucho é organizado

O jogo tem 1 MB, dividido em 32 bancos de 32 KB. Este cartucho usa o formato LoROM: dentro de cada banco, os endereços vão de `8000` a `FFFF`.

Você vai ver endereços como `03:8257`: banco 03, endereço 8257. Para achar isso no arquivo:

```
posição = banco × 8000 + (endereço − 8000)      em hexadecimal
03:8257 = 3 × 8000 + 0257 = 18257
```

Quase todo erro de iniciante nasce de uma conta errada aqui. Por isso os scripts têm uma função só para ela, a `f2`.

## 4. Achar os textos

```
python ferramentas/textos.py
```

Uma parte do resultado:

```
00:925f     MENU
02:d4da     ENTER PASSWORD
03:8258   In the Sultan's absence the
03:8279   Grand Vizier JAFFAR rules with
```

Neste jogo os textos estão em ASCII, abertos. É o caso mais fácil. Em outros, cada letra tem um código próprio e é preciso descobrir a tabela primeiro.

Agora olhe os bytes em volta da primeira frase:

```
05 20 49 6e 20 74 68 65 20 53 75 6c 74 61 6e ...  0d 0d 20 47 72 61 6e 64
```

| Byte | O que faz |
|---|---|
| `05` | linha da tela onde o texto começa |
| `20 49 6e...` | as letras: " In the Sultan..." |
| `0d` | desce uma linha; o jogo usa dois |
| `00` | fim do texto |

Cada linha aceita até 31 letras.

## 5. Quando a frase em português não cabe

Português costuma ser mais longo que inglês. Se você escrever por cima, invade o texto seguinte.

A saída é escrever a frase nova em um espaço vazio e mudar o endereço que o jogo usa. São dois passos.

**1. Achar quem usa o texto:**

```
python ferramentas/dis.py original/usa.sfc refs 03:8257
03:8257 ['03:80dd LDX #x']
```

A instrução em `03:80dd` carrega o endereço 8257. Nos bytes, ela é `a2 57 82`. O endereço aparece ao contrário, com o byte menor primeiro.

**2. Trocar o endereço.** O banco 03 tem quase 15 mil bytes vazios, a partir de `03:c5be`. Os textos novos vão para lá, e a instrução passa a apontar para eles.

O `monta.py` faz isso com a função `troca`. Ela confere se os bytes antigos são os esperados antes de escrever:

```
troca(3, 0x80dd, b'\xa2\x57\x82', ...)
```

> **Dica:** nunca escreva sem conferir o que havia antes. Se o endereço estiver errado, o programa para na hora, e você não perde horas procurando um travamento.

## 6. Letras com acento

![Como nasce um acento](imagens/02_acento.png)

A fonte começa na posição `20114` do arquivo. Cada letra ocupa 16 bytes, dois para cada uma das 8 linhas, e o desenho está no primeiro byte de cada par:

```
00 ff 00 ff fc ff 06 ff 7e ff c6 ff 7e ff 00 ff      letra a
```

Cada byte é uma linha de 8 pontos. `fc` é `11111100`: seis pontos acesos e dois apagados.

As posições `b8` a `ff` da fonte estavam vazias. Os acentos foram colocados ali, no mesmo código que o Python usa em `latin-1`. Assim, a letra "ã" do texto vira o número certo sem nenhuma tabela.

- **Minúsculas:** as duas linhas de cima estão livres. O acento entra nelas.
- **Letra i:** o pingo sai antes de o acento entrar.
- **Maiúsculas:** ocupam a altura toda. Uma linha repetida do meio é retirada para abrir espaço.
- **Ç:** o rabinho entra embaixo.

## 7. Menus e avisos

Os menus também têm códigos no meio do texto:

```
01 00 01 20 47 41 4d 45 20 53 54 41 52 54
```

`01` avisa que vem uma posição. Os dois bytes seguintes são a coluna e a linha. Depois vem o texto, " GAME START".

Há dois jeitos de traduzir:

| Quando | O que fazer |
|---|---|
| O texto novo cabe no espaço | escrever no lugar, completando com espaços |
| Não cabe | escrever no espaço vazio e trocar o endereço |

Dois cuidados que só aparecem na tela:

- **A caixa.** "FIM DE JOGO" é maior que "GAME OVER". A janela precisou ficar mais larga.
- **Os números.** "FASE" é menor que "LEVEL". O número vinha numa posição fixa e sobrava um buraco. Foi preciso recuar a posição dele no código.

"PUSH START BUTTON" não é texto: é um desenho de 16 quadradinhos. O `monta.py` desenha "APERTE START" no lugar, com as letras do próprio jogo.

## 8. Créditos: outra fonte, outro problema

Nos créditos o jogo usa letras com relevo, e a troca da fonte normal não vale lá. Faltavam ç, ã, ú e @.

A solução foi uma rotina nova, pequena, que roda quando os créditos abrem e envia esses desenhos para a memória de vídeo. Para encaixá-la:

1. Escreva a rotina no espaço vazio.
2. Escolha uma chamada que o jogo já faz naquele momento.
3. Troque essa chamada pela sua rotina.
4. No fim da sua rotina, chame a original. O jogo segue como antes.

Esse truque se chama gancho. A palavra "THE END", que também é desenho, virou "FIM" do mesmo jeito.

Os nomes das pessoas ficam sempre iguais. Só os cargos mudam.

### A tela de título

O bloco verde embaixo do logotipo ("Prince of Persia is a registered trademark...") também é desenho, e está comprimido. Procurar essas palavras no arquivo não dá em nada.

O jogo descomprime a imagem na memória e só depois a manda para a tela. O gancho entra entre as duas coisas, em `03:960a`:

1. Deixe o jogo descomprimir a imagem 07.
2. Por cima, escreva os quadradinhos novos e o mapa que diz onde cada um fica.
3. Devolva o controle. O jogo mostra a sua versão, com o mesmo efeito de entrada.

As letras saem da própria tela: o `titulo.py` roda o seu jogo até o título, recorta cada letra e escreve as frases novas com elas. Só o "é" precisou ser montado, com um acento sobre o "e".

O limite é a quantidade de quadradinhos: havia 235, usados pelo texto em inglês. "Todos os direitos reservados" não cabia na largura da tela e virou "Direitos reservados".

## 9. Traduzir sem parecer tradução

A tradução certa ao pé da letra costuma soar estranha.

| Inglês | Ao pé da letra | Como ficou |
|---|---|---|
| rules with an iron fist of tyranny | governa com um punho de ferro de tirania | governa com mão de ferro |
| Marry him... or die | Case-se com ele... ou morra | casar com ele... ou morrer |
| Best time | Melhor tempo | Recordes |

1. Entenda a cena, não só a frase.
2. Feche o inglês e leia em voz alta.
3. Onde tropeçar, reescreva.
4. Confira se cabe: 31 letras por linha.

## 10. Fechar o jogo

```
mkdir pronto
python ferramentas/monta.py "pronto/Prince of Persia PT-BR.sfc"
```

O final do script refaz a conta de conferência do cartucho, que fica em `00:ffdc`. Sem ela, alguns aparelhos e emuladores reclamam que o jogo está com defeito.

## 11. Testar tudo

O `roda.py` abre o jogo sem janela, aperta os botões e tira fotos:

```
$env:NUCLEO = "C:\Karamelo\cores\snes.dll"
python ferramentas/roda.py "pronto/Prince of Persia PT-BR.sfc" saida "w1500 f w300 f"
```

`w1500` espera 1.500 quadros, a 60 por segundo. `f` tira uma foto. `b3` aperta Start.

O teste mais importante compara as fases com as do jogo original:

```
python ferramentas/fases.py
```

Ele abre as 20 fases e os treinos nas duas versões, com os mesmos botões, e compara ponto por ponto. A única diferença deve ser o texto.

### Lista de testes

- Abertura inteira, sem apertar nada
- Pular a abertura com Start
- Todos os menus, a tela de senha e as opções
- Todas as fases abrindo
- Morte, pausa e avisos de tempo: minutos, segundos e tempo esgotado
- Final e créditos até a última linha

## 12. Fazer o patch

Você não pode distribuir o jogo traduzido, mas pode distribuir a diferença entre ele e o original. O formato BPS é bom para isso: ele confere a versão do jogo antes de aplicar.

Programas gratuitos como o Floating IPS criam o patch a partir dos dois arquivos. Coloque junto um texto com as instruções, a versão certa do jogo e a autoria.

## 13. Levar a ideia para outro jogo

1. Rode o `textos.py`. Se aparecer texto, ele está aberto.
2. Se não aparecer, o jogo usa uma tabela própria ou guarda o texto comprimido.
3. Troque **uma** letra e veja na tela.
4. Ache quem aponta para o texto.
5. Procure espaço vazio: trechos longos de `00` ou `ff`.
6. Faça uma tela inteira antes de fazer todas.

## 14. O que este trabalho não cobre

- O logotipo *Prince of Persia* ficou como no original.
- As fases foram abertas e comparadas, mas não jogadas até o fim.
- As vozes: a dublagem está pronta no patch, mas não é explicada aqui.

## Os scripts

| Arquivo | Para que serve |
|---|---|
| `ferramentas/prepara.py` | confere a versão do jogo |
| `ferramentas/textos.py` | lista os textos e os endereços |
| `ferramentas/dis.py` | mostra o código do jogo e quem usa um endereço |
| `ferramentas/monta.py` | cria o jogo em português, só com textos |
| `ferramentas/titulo.py` | escreve a tela de título com as letras do jogo |
| `ferramentas/roda.py` | roda o jogo sozinho e tira fotos |
| `ferramentas/fases.py` | compara todas as fases com o original |

Prince of Persia pertence aos seus respectivos donos. Este material não inclui o jogo e não tem ligação com os donos da marca.
