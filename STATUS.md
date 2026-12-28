# GT2-NET: Gran Turismo 2 (Arcade, SCUS-94455 v1.1) online

**Driver v1 em 22/12/2026: funciona entre dois emuladores** (`patch/gt2_link.c`). Imagem de disco pronta e testada nos emuladores. PS1 real e fim de corrida: não testados.

## Driver
- Compilar: `python -I patch/build_patch.py analysis/extracted/SCUS_944.55 build/gt2_net.exe`. Cabo: `tools/cable.py` (portas 89xx). Subir: `tools/reboot.sh A B`. Jogar por script: `tools/play.py`.
- **Imagem:** `cd_patched/` (.bin/.cue). Gerar: `python -I ../DUKE-NET/tools/inject_exe.py "disc/Gran Turismo 2 (Arcade Mode) (v1.1).cue" cd_patched SCUS_944.55 build/gt2_net.exe`; conferir: `tools/imgcheck.py` (10 setores mudam, todos no EXE, EDC/ECC certos). Emuladores pela imagem: `DISC=1 tools/reboot.sh A B`.
- **Adversário na fila:** `powershell -ExecutionPolicy Bypass -File tools\live.ps1` (parar: `-Stop`). Emulador A pela imagem, no master server, jogado por `tools/bot.py` (convidado; escolhe carro da garagem e corre sem conhecer a pista; não mexe na pausa nem no menu pós-corrida). Logs `emulator/bot.log` e `cable_nbA.log`. O `S0` do bot depende do build.
- Uso: os dois entram em 2 PLAYER BATTLE; quem chega antes espera (a tela congela no meio do efeito, sem aviso; triângulo desiste). O host é o P1 e escolhe Road/Rally e a pista.
- Home Garage = carros do host, Guest Garage = carros do convidado, nos dois consoles. Opções de corrida = as do host.
- Voltar ao menu ARCADE MODE encerra a sessão e devolve garagem e opções próprias (também se o cabo cair no meio).
- Lockstep: cada leitura de controle (800838f8) é um tick; atraso de 3 ticks (100 ms na corrida). Cada jogador vê só o seu carro, em tela cheia.
- Casa do driver 801da400..801de680 (16 bytes livres); bloco no EXE em 80034000 (só no disco), carregador em 8006e998. Ganchos residentes: 8005db34 e, com o driver dentro, 8007d21c. Tag 14 `gt2` no netbridge (**as duas pontas precisam do netbridge.py atualizado**).
- O que precisa ser igual nos dois além das garagens: opções (801c96b0, 536 bytes) e a **memória dos menus 801d5374 (7 bytes: última escolha em cada tela)**. Sem ela, históricos diferentes abrem telas em cursores diferentes.

| Teste do driver (2 emuladores) | Resultado |
|---|---|
| Garagens diferentes (9 e 3 carros), troca | iguais byte a byte nos dois |
| Corrida Road, cabo direto | 30,0 ticks/s, 2,00 vblanks/tick, 0 desync |
| Road com 40 ms + 0-10 ms de jitter e 2% de perda por sentido | 30,0 ticks/s, 0 desync |
| Rally, mais de 60 s, mesma rede simulada | 0 desync; em outra corrida, 708 ticks comparados inteiros, só +b34 (voz do SPU) difere |
| Pausa, replay, saída, 2a sessão sem reiniciar, papéis trocados | OK |
| Um console reiniciado com o outro ligado | pareia de novo |
| Cabo cortado na corrida | os dois seguem locais; garagens devolvidas ao voltar ao menu |
| Boot pela imagem de disco nos dois, corrida e saída | 30 ticks/s, 0 desync, garagens devolvidas |
| Prova negativa: 1 bit de um carro trocado só no B | desync acusado nos dois |
| Históricos de menu diferentes de propósito | telas iguais |

O jogo original também muda 2 bytes do Escudo na garagem ao correr (+1e e +20, 37->33): não é o driver.

## Conclusão
Viável: driver SIO1 + lockstep de inputs, cada jogador com o carro da própria garagem e tela cheia.
- Passo de simulação fixo: a física não depende do relógio, então não precisa de relógio virtual.
- O 2 Player Battle já aceita "Home Garage" e "Guest Garage": o carro do oponente entra pela garagem guest.
- O jogo não usa SIO1 (nenhum acesso encontrado).

## Disco
- `SCUS_944.55` (800108xx boot; residente a partir de 8005d5c0), gp não usado. `GT2.OVL`: 6 overlays gzip, todos em **80010000**:
  0 corrida, 1 título, 2 menu Arcade, 3 ?, 4 menu GT (inclui GTBattleMenu), 5 filmes. O código residente nunca é trocado.
- `GT2.VOL` (LBA 473): `tools/vol.py` lista/extrai. Tem `carparam/usa_gtmode_data.dat.gz` (peças do modo GT) e todos os carobj.

## Corrida (overlay 0)
- Objeto RaceDevelopment, vtable 8002ef90. Frame: 80080984; passo de simulação **80015b64**; fim/ritmo 80080a70 (VSync(n) = 8007d19c).
- Ritmo medido em 2P: 156 frames em 313 vblanks = **30 fps** (intervalo = config+8 = 2).
- Relógio de vblank 801f0440 (+0 total, +4 desde o último frame).
- Controles: 80015b94 e 80015ba0 chamam 80014bb4(pad) -> pads em **800a92c8** e **800a9378** (0xb0 cada).
  Saída decodificada: +8c mantido, +90/+94/+98 bordas/repetição, +9c.. analógico.
  Ações: 001 esq, 002 dir, 004 acelera, 008 freia, 010 freio de mão, 100 marcha+. A decodificação usa a configuração local de botões
  (801c96b0+10+82*i): mandar pela rede a saída, não o botão bruto.
- **800838f8** (residente) é a única leitura de controle de todos os overlays (menus e corrida).
- Carros: 800a9428 + 0xb40*i (até 6). Simulação 8003ebe8.
- Fora do checksum: +000, +804..+814 (vista), +aa4..+b3b (sons do carro, vozes do SPU).

## Config e carros
- Config da corrida **801d562c** (1420 bytes): +8 intervalo, +0a modo (0 = 2P, 4 = 1P), +54 varia entre execuções (local?), +5a nº de carros,
  **+5c + 208*i = carro**: +0 id, +4 cor, +8 peças e ajustes (132 bytes), +8c.. flags (transmissão etc.), +90 nome.
- 801de68a + 448*i: dados derivados, montados por 8007710c a partir do bloco do carro. Saíram idênticos nos dois lados.
- Garagens: 801cd324 (home) e 801d134c (guest), 16424 bytes: contagem (u16) + 100 x **164 bytes** a partir de +4
  (+0 id, +4 cor, +8 peças/ajustes 132 bytes, +8c id). Construção: 80010b24 / 80010c84 (overlay 2).
- 8001340c (overlay 2) enche as duas garagens; nenhum código a chama. Serve para teste, mas não grava +8c.
- Save `BASCUS-94455GAME` (32768 bytes, 4 blocos): +200 = cópia de 801c96b0 (31900 bytes); **garagem em +3e74**; CRC32 de [0,7e9c) gravado em +7e9c.
  Conferência 8006a274; carga da Home 8006a1d8 (só a Home no boot), da Guest 8006a214.
- Do registro da garagem para o bloco da corrida o jogo troca alguns bytes de peças: +78 (0->2, 4->7) e, no Escudo, +16/+18 (25->21).
  Igual nos dois lados; por segurança, comparar o bloco de 208 bytes já montado.
- Opções que também precisam ser iguais (Race Options, ficam no save): voltas, Car Damage, Tire Damage, Handicap, Slow Car Boost.

## Testes (medidos)
| Teste | Resultado |
|---|---|
| Mesma corrida, 600 e 1500 frames, com e sem 0-4 / 0-3 vblanks extras | física idêntica; só índices de voz diferem |
| **2 emuladores, cada um com seu boot, garagens invertidas (home<->guest), 700 frames desde o frame 0, atraso só no B (1416 x 1953 vblanks)** | **física, config e derivados idênticos** (exceto config+54, áudio) |
| **Save real** (`D:\BASCUS-94455GAME`, 9 carros): Home carrega sozinha no boot, Guest por "Load Guest Garage" | as duas garagens na RAM iguais ao arquivo, byte a byte |
| **2 emuladores com carros do save, Home/Guest invertidas, 700 frames, atraso só no B**: Skyline R34 367hp x FTO 187hp (1413 x 1980 vblanks); Espace F1 818hp x Escudo 981hp (1430 x 1970) | **física, config e derivados idênticos** (mesmas exceções) |
| Tela cheia: v0=1 em 80015ad4; vista do P2: a1=1 na entrada de 80010000 | P1 e P2 OK, com minimapa e HUD próprio; física igual |
| Corrida de 1P com CPUs | a grade de adversários é sorteada: precisaria trocar a config inteira |

Ferramentas: `tools/menustate.py`, `flow.py`, `flowcmp.py`, `det.py`, `detcmp.py`; `emulator/probe.lua`.
Os inputs simulados são simples (acelerar, frear, virar) e os carros passam boa parte do tempo no muro.

## Memória para o driver
Canário intacto do menu 2P até 300 frames de corrida: 801d6640 (15104 bytes), 801da3c0 (17088), 8000ae00 (12672, área do kernel: evitar no PS1 real).
As duas primeiras ficam na estrutura global do jogo: falta provar que o save/replay não as usa. 80108ac0 não serve (em uso, travou); 801684c0 não chegou a ser testado.

## PS1 real x emulador, 1ª sessão (2026-12-22, 19:52): pista errada
Cabo limpo (117647 baud, 0 erros de CRC), mas os menus divergiram. Achados:
- **Menus dependem do CD.** A pista (e o carro) só aceita X quando a prévia terminou de ler (leitor 80015824/80015944 em sys+548, dono sys+550).
  Console rápido aceita e sai; o lento recusa o mesmo X, continua na tela e ainda muda de pista. Reproduzido em 2 emuladores com `CDLAG=40` vblanks em um só.
- Correção: "leitura pronta" só vale no tick em que os dois já a informaram (`g2_poll2`), sem mostrar progresso antes. A soma inclui a pista (800f3688) e a prévia pronta (sys+684).
- O gêmeo na overlay 0 (80048390/800483cc) **não** pode ser sincronizado: alimenta uma tela de carregamento que não lê o controle (travou os dois).
- O link agora só começa com a tela 2P parada (>= 60 quadros, sem transição nem leitura): antes, quem esperava há minutos entrava com outro estado (desync no tick 0).
- Testes (`tools/variants.sh`, `play.py enter:/quick:`): sem a correção, pistas diferentes; com ela, Red Rock, Seattle Short, Grindelwald (CD lento em B) e
  Super Speedway (da imagem) iguais, 0 desync, saída ao menu OK. As duas pontas precisam da mesma versão do driver. **PS1 real com esta versão: ainda não testado.**

## Travamento no meio da corrida (2026-12-22, 20:35, PS1 x emulador): corrigido
- O driver mora em 801da400, **dentro da gravação de replay do P2** (801da170, 17688 bytes; P1 em 801d5c58). Só 404 bytes cabiam antes do código.
  Passando disso, o jogo sobrescrevia o driver e a CPU saltava para 20b7205c (PCSX-Redux mostra "Idle"). Direcional grava pouco, analógico grava a cada quadro:
  por isso os testes curtos e digitais não pegaram.
- Correção (`g2_overlay`): em 2P, as duas gravações dividem a área do P1 (801d5d54 e 801d7f54, 8704 bytes cada; cheia, só para de gravar).
  Salvar/carregar replay 2P (800698a8/80069a24) usa o endereço novo (`rec_save`/`rec_load`).
- Testes: caso que travava passa; 2m45 com analógico sempre mexendo (`-D FAKEAN`), P1 cheio, P2 623 bytes, driver intacto (`tools/recchk.py`), 0 diferenças; ida e volta do save OK.
- A partida das 20:32 seguia em sincronia: as 8 últimas somas iguais; a diferença do tick 2945 foi passageira e **não foi explicada**. Agora th_stats[22]/[23] contam diferenças e a última.
- Ghost de 1P em 801da170: ver "Time Trial travava", abaixo.
- `emulator/probe.lua` agora grava em `ipc/paused.txt` toda parada do emulador (antes o registro falhava calado). `tools/procram.py` lê a RAM de um emulador parado.

## Link / Local, saída automática e porta 2 (2026-12-22, noite)
- **2 Player Battle -> tela nova "Link 2 Players" / "Local" -> Road Race / Rally.** Código em `patch/gt2_menu.c`, imagens por `tools/banners.py` (fotos dos banners do jogo).
  Fica no EXE em 80040000 (setor 121 do disco) e o driver lê para 80054000 toda vez que o menu carrega (`g2_overlay`). VRAM usada: 640..703 x 256..426.
  Sem o disco modificado (EXE puro + disco original) a tela nova não aparece; `start_emulator.ps1` agora sempre usa cd_patched.
- **Link:** a tela Road/Rally fica viva esperando; só o triângulo responde (volta). **Local:** jogo original, porta 2 normal, nunca pareia.
- **Queda ou saída do outro (`S.back`, `go_back`):** o console ignora os controles e volta sozinho ao ARCADE MODE. Na corrida/replay: 800a8b10=1 e 801ef3a1=2 (pula o menu
  pós-corrida); no menu pós-corrida: 80047718 passa a devolver 0; nos menus: triângulo automático. Limite sem resposta: 7 s na corrida, 15 s fora dela; quem sai avisa (mensagem 'L' 0) e aí é na hora.
- **Porta 2 ignorada** enquanto há sessão e durante a volta ao menu.
- Driver agora em **801da270** (o cabeçalho do fluxo 2 acaba em 801da26c), 376 bytes livres até 801de688.
- Testes (2 emuladores): queda em 2P, escolha de carro, carregamento, corrida, pausa, menu pós-corrida e replay: os dois no menu, em 2 a 14 s. Emulador desligado na corrida: 13 s.
  Porta 2 apertada na corrida e na pausa: sem efeito. Corrida longa (4800 ticks) com analógico, saída normal e um em Link/outro em Local: OK, 0 diferenças.
  Ferramentas: `play.py` (`drop:I`, `kill:I`, `local`, `port2`, `moving`), `tools/t_choice.py`, `tools/mkimg.sh`, `tools/vram.py`.
- As duas pontas precisam da mesma imagem.
- Adiado pelo usuário (prioridade baixa): desbloqueáveis/bônus no online.

## PS1 real x emulador com a imagem nova (2026-12-22, 23:07-23:19)
- Pareou pela tela Link 2 Players; duas partidas (7 min e 1,5 min de corrida), as duas encerradas pela saída normal (end=1), sem travar. Repareou sozinho depois da primeira.
- Rede: 0 erro de CRC, 8 quadros recuperados, 1 perdido.
- 6 conferências diferentes em 1395, todas na primeira partida (ticks 4113, 9345, 10577..10657); as seguintes voltaram a bater. Causa não investigada. Segunda partida: nenhuma.
- Não exercitado nos registros: desligar o PS1 no meio da partida e a porta 2 no PS1 real.

## Diferenças passageiras: alarme falso, corrigido (2026-12-27)
- As 6 diferenças do PS1 real (e quase certamente a do tick 2945) eram da **conferência**, não da corrida. O objeto de som do carro vai de +aa4 a +b3b e tem 4 sons contínuos
  de 8 bytes (+b18, +b20, +b28, +b30), cada um com o número da voz do SPU em +4. A soma pulava b1c, b24 e b34, mas incluía **+b2c**: rodas fora do asfalto (superfície 1).
  A voz é escolhida em círculo (801efc20) entre as livres, o que depende do ritmo de cada console.
- Reproduzido nos emuladores (`t_grass.py` + `t_state.py N voice`): 55 diferenças; tick a tick, só +b2c difere, o resto dos dois carros é idêntico. `state_sum` agora pula +aa4..+b3b: 0 com o mesmo teste.
- Uma ponta com versão antiga e outra nova acusam diferenças o tempo todo, sem efeito na partida.

## Fim de corrida (2026-12-27, 2 emuladores)
- Bandeirada, resultados, placar, replay, Try Again (3x) e Exit: iguais nos dois, 0 diferenças em 914 conferências, driver intacto (`t_round.py`). A volta final foi marcada à mão (carro+634 = volta atual; config+0f = total).
- **Save Replay bloqueado com link ativo** (cursor 8005ad82 == 2: só cima/baixo passam). Os botões são comuns, mas cada console tem o seu cartão: um jogador gravaria ou apagaria (L1+R1) no cartão do outro. No Local continua igual.

## Time Trial travava com o disco modificado: corrigido (2026-12-28)
- **Vale para toda imagem anterior, inclusive a beta publicada:** o Time Trial de 1 jogador travava ao começar (pc 801da358). O fantasma mora em 801da170 (mesma área da gravação do P2) e o jogo limpa essa área na largada, em cima do driver.
- Agora o driver só está na memória nos menus Arcade e numa partida com link. O blob fica só no disco (EXE 80034000, setor 97); um carregador de ~200 bytes em **8006e998** (função residente que nada chama),
  chamado de 8005db34 a cada overlay, lê o driver para 801da270 quando o menu Arcade abre. Em qualquer outro overlay sem sessão (ou no título) `leave()` desliga o SIO1, devolve o gancho 8007d21c e sai.
  O gancho 8007d21c também diz se o driver está dentro (`tools/t_in.py`). 1 jogador, título, replays e Local rodam o código original; `rec_save`/`rec_load` saíram.
- Entre o menu e a corrida passa um overlay intermediário: com sessão ativa o driver fica (sair ali derrubava o link).
- O EXE sozinho não basta mais: o driver é lido do disco, então cada build exige `tools/mkimg.sh` e boot com cd_patched. `build/gt2_net.map` precisa acompanhar (`cp patch/gt2.map build/gt2_net.map`) para o `recchk.py`.
- Testes (2 emuladores, pela imagem): Time Trial com volta, fantasma gravado e carregado do cartão e correndo junto; replay 2P do Local (gravado com a versão anterior) aberto no Replay Theater;
  Time Trial e Local seguidos de link; corrida, bandeirada, Try Again, resultados e Exit com 0 diferenças; Rally com o Escudo da garagem, 0; queda da sessão 10 s; emulador desligado 13 s; porta 2 sem efeito.
- No save de teste o Rally só aceita o Escudo; os outros carros da garagem aparecem apagados.
- `t_round.py` marca a volta em um console de cada vez: às vezes isso gera 1 diferença naquele instante (não é do jogo).
- Na tela Road/Rally com link só o host manda: o convidado não consegue sair por ela.

## PS1 real com a imagem de 2026-12-28 (manhã)
- Time Trial OK (não trava mais), partida online, Try Again, porta 2 sem comandos, PS1 desligado no meio (emulador no menu em 12 s): 693 conferências, 0 diferenças.
  Servidor de partidas fora do ar nesse dia; usado `tools/live.ps1 -Direct` + `netbridge.py --serial COM3 --hdlc --udp-bind 127.0.0.1:8912 --peer 127.0.0.1:8911` (sem `-I`: o pyserial fica no site do usuário).
- **O controle na porta 2 vibrava na partida online: corrigido.** O jogo manda a força do carro i para o controle i (80013684, overlay 0: +90/+92/+94 do objeto do controle). Com link, só o carro do jogador local, na porta 1
  (antes o convidado sentia o carro do host). No Local é o código original. Teste: `t_rumble.py`: link, porta 2 sempre 0 e porta 1 = carro próprio nos dois papéis; Local, as duas vibram.
- Fantasma "só sombra e teto": é do jogo, o disco original mostra igual (`t_ghostlook.py`, `analysis/fantasma.png`).
- Driver com só 16 bytes livres em 801de688: qualquer adição precisa cortar algo.

## Não testado
No PS1 real: a correção da vibração. Internet real entre duas casas (e o servidor precisa voltar).
Cartão do emulador B: versão de 3 carros do save (`analysis/save/B`). `tools/mkcard.py` monta cartões; vazios antigos em `analysis/save/oldcards`.

## Próximos passos
1. Aviso de "esperando o outro jogador" na tela.
2. Trocar a beta publicada (trava no Time Trial) pela imagem atual. Refazer a imagem (e o release) a cada mudança do driver.
