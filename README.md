# GT2-NET — Gran Turismo 2 online (PS1)

Patch para o **Gran Turismo 2** de PlayStation (disco Arcade Mode, USA, SCUS-94455 v1.1) que leva o **2 Player Battle pela internet**: dois consoles (ou emuladores), cada um com o próprio carro em **tela cheia**, em vez da tela dividida.

> **Estado: beta.** Funciona entre dois emuladores e contra um PS1 real: corrida completa até a bandeirada, resultados, replay, Try Again e saída, com 0 diferenças entre os consoles. Ainda não foi testado numa ligação de internet real entre duas casas. Detalhes em [STATUS.md](STATUS.md).
>
> **A v0.9 travava no Time Trial de 1 jogador.** Se você aplicou a v0.9, aplique a versão nova no CD **original** (o patcher avisa se você tentar em cima da antiga).

O jogo não usa o cabo link: o driver serial é novo, escrito em C (Psy-Q) e injetado no executável original.

## Download

Baixe o patcher em **[Releases](https://github.com/play134/GT2-NET/releases)** e arraste o `.cue` do seu CD para cima do `GT2-NET-patcher.exe`. Ele confere se o CD é a versão certa, aplica o patch e grava uma cópia numa pasta nova. O CD original não é alterado. O pacote não contém arquivos do jogo: as imagens da tela Link 2 Players / Local são montadas pelo patcher a partir das texturas do seu próprio CD (`GT2.VOL`), e o release leva só o texto e a paleta novos.

## Como jogar

1. Os dois consoles rodam o CD com patch, **na mesma versão**.
2. Cada console fala serial com um PC rodando o **[netbridge](https://github.com/play134/netbridge)** (versão com a etiqueta `gt2`):
   ```powershell
   python netbridge.py --serial COM3 --server SERVIDOR:51134
   ```
   No emulador ([PCSX-Redux](https://github.com/grumpycoders/pcsx-redux), SIO1 em modo Raw), troque `--serial COM3` por `--tcp-connect 127.0.0.1:PORTA`.
3. **ARCADE MODE → 2 PLAYER BATTLE → LINK 2 PLAYERS.** Quem chega antes espera (triângulo desiste). **LOCAL** é o jogo original, com o 2º controle.
4. O host (P1) escolhe Road Race ou Rally e a pista. Cada um escolhe o carro da **própria garagem**: Home Garage são os carros do host, Guest Garage os do convidado, nos dois consoles. As opções de corrida são as do host.
5. Voltar ao ARCADE MODE encerra a sessão e devolve garagem e opções de cada um, também se a conexão cair.
6. **Save Replay fica bloqueado em link**, porque cada console tem o seu cartão de memória e um jogador gravaria no cartão do outro. No Local funciona normalmente.
7. Fora das partidas em link (1 jogador, Time Trial, replays, Local), o jogo roda o código original: o driver só fica na memória nos menus Arcade e durante a sessão.

**Console real:** adaptador USB-serial de 3,3 V, cabo de 3 fios (TX, RX, GND), 117 647 baud.

## Como funciona

- **Lockstep de inputs:** cada leitura de controle é um tick. Os consoles trocam só os controles, com 3 ticks de atraso (100 ms na corrida), e simulam a mesma corrida. A física do GT2 tem passo fixo, então não precisa de relógio virtual.
- **Garagens e menus sincronizados:** os carros do convidado entram pela Guest Garage; opções e a memória dos menus do host vão para os dois, para as telas abrirem iguais.
- **Leitura de CD:** a escolha de pista e carro só vale no tick em que os dois consoles já terminaram de ler a prévia, porque um console com CD mais lento recusaria o mesmo botão.
- **Checagem de consistência:** um checksum do estado da corrida vai pelo link, e uma divergência é acusada nos dois.
- **Queda:** se o outro sumir (7 s na corrida, 15 s fora dela) ou sair, o console volta sozinho ao ARCADE MODE.
- **Camada de link:** quadros `7E tipo corpo CRC16 7E` com go-back-N, a mesma dos patches do Duke e do THPS.
- **Memória:** o driver fica no disco e é lido para a área do fantasma/replay do P2 quando o menu Arcade abre; fora do menu Arcade e da partida em link ele sai e devolve o jogo original.
- **Vibração:** em link, cada console só sente o próprio carro, na porta 1.

## Compilar

Requisitos: Psy-Q SDK em `C:\psyq`, Python 3 e o seu CD (bin/cue).

```powershell
python -I tools\iso.py "C:\caminho\Gran Turismo 2 (Arcade Mode) (v1.1).bin" analysis\extracted
python tools\banners.py                           # gera build\banners.bin (tela Link 2 Players / Local)
python -I patch\build_patch.py analysis\extracted\SCUS_944.55 build\gt2_net.exe
```

O `banners.py` monta as imagens da tela Link 2 Players / Local a partir dos banners do próprio jogo: ele precisa de uma cópia da VRAM do menu principal (`analysis\vram_main.bin`, tirada no PCSX-Redux com `tools\vram.py`) e do Windows para desenhar o texto.

O `build_patch.py` confere o SHA-1 do executável original antes de gravar. Para gerar o patcher do release: `python release\make_release.py vX.Y`, depois commit de `release/` e a tag `vX.Y`.

## Organização

| Pasta | Conteúdo |
|---|---|
| `patch/` | Driver (`gt2_link.c`), tela Link/Local (`gt2_menu.c`), linker e `build_patch.py` |
| `tools/` | Emulador, testes automatizados (`play.py`, `bot.py`), análise e geração de imagens |
| `release/` | Patcher, `make_release.py` e `gt2_banners.py` (monta as imagens do menu a partir do CD) |

## Créditos

- **play134**: engenharia reversa, driver de link e netbridge. YouTube: [@play134](https://www.youtube.com/@play134).
- **grumpycoders**: [PCSX-Redux](https://github.com/grumpycoders/pcsx-redux), usado em todos os testes.

Gran Turismo é marca da Sony Interactive Entertainment. Este projeto não contém nem distribui arquivos do jogo.
