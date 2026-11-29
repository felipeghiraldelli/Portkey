# Portkey — guia rápido (sem computador)

Este guia explica como instalar o Portkey do zero (por exemplo, depois de
formatar o iPad), como mantê-lo funcionando toda semana e como guardar seus
jogos e saves. Nada aqui precisa de computador, a não ser onde está escrito.

## Onde fica cada coisa

| O quê | Onde fica | Some se eu formatar o iPad? |
|---|---|---|
| O app Portkey (`Portkey.ipa`) | [Releases do GitHub](https://github.com/felipeghiraldelli/Portkey/releases) — cada compilação vira uma release que não expira | Não |
| A fonte do SideStore (instala e atualiza o Portkey) | `https://github.com/felipeghiraldelli/Portkey/releases/download/source/portkey-source.json` | Não |
| Os jogos (pastas `Game Files`) | No iPad, dentro da pasta do Portkey | **Sim** — guarde uma cópia no iCloud Drive ou num pendrive |
| Os saves dos jogos | No iPad, dentro do Portkey | **Sim** — faça backup (veja abaixo) |
| As DLLs e configurações de cada jogo | Dentro do próprio Portkey (perfis) | Não |

## 1. Guarde agora (antes de precisar)

1. **Jogos:** copie cada pasta `Game Files` para o iCloud Drive ou um pendrive
   USB-C, com o nome do jogo (ex.: `HP3 Game Files`).
2. **Saves:** no Portkey, abra **Ajustes › Saves** e exporte o backup (um
   arquivo `.zip`). Guarde-o no iCloud Drive. Faça de novo de vez em quando.
   - Alguns jogos (como o Prisioneiro de Azkaban) também guardam saves dentro da
     própria pasta do jogo; copiar a pasta do jogo depois de jogar guarda esses
     também.

## 2. Instalar do zero (iPad formatado ou novo)

1. **Instale o SideStore.** Ele é o app que instala apps fora da App Store com
   a sua conta Apple grátis.
   - No iPadOS 27 existe o **SideInstaller**, que instala o SideStore no próprio
     iPad, sem computador. É um app de terceiros: leia a página oficial dele no
     GitHub antes, porque ele pede a sua conta Apple e instala um perfil.
   - Alternativa segura: pedir um computador emprestado **uma vez** e usar o
     instalador oficial indicado no site do SideStore.
2. **Adicione a fonte do Portkey** no SideStore (aba de fontes, botão +):
   `https://github.com/felipeghiraldelli/Portkey/releases/download/source/portkey-source.json`
3. **Instale o Portkey** pela fonte.
4. **Memória (iRAM+):** instale o iRAM+, entre com a sua conta Apple, escolha o
   Portkey, toque em **Add Increased Memory Limit** e reinstale o Portkey.
   Depois disso o iRAM+ pode ser apagado se precisar de espaço.
5. **JIT:** abra o Portkey e siga o pareamento no próprio iPad (Ajustes ›
   Privacidade e Segurança › Modo de Desenvolvedor › "Pair with Madeira").
6. **Jogos:** pelo app Arquivos, copie as pastas `Game Files` do iCloud Drive ou
   do pendrive para a pasta do Portkey. No Portkey, adicione cada jogo
   escolhendo o programa dele (veja a tabela abaixo). O perfil do jogo é
   aplicado sozinho, inclusive as DLLs que ele precisa.
7. **Saves:** em **Ajustes › Saves**, restaure o `.zip` do backup.

| Jogo | Programa para escolher |
|---|---|
| Harry Potter e o Prisioneiro de Azkaban | `Game Files/system/hppoa.exe` |
| Harry Potter e o Cálice de Fogo | `Game Files/gof_f.exe` |
| Harry Potter e a Câmara Secreta | `Harry Potter and the Chamber of Secrets/system/Game.exe` |

**Câmara Secreta (HP2):** além do jogo instalado, a pasta `system` precisa do
`ddraw.dll`, do `D3DImm.dll` e do `dgVoodoo.conf` do
[dgVoodoo2](https://github.com/dege-diosg/dgVoodoo2/releases) (pasta `MS/x86` do
zip), com `OutputAPI = d3d11_fl11_0`, `FullScreenMode = false` e
`dgVoodooWatermark = false`. Eles não vêm no Portkey porque o dgVoodoo2 não é
código aberto. Guarde a pasta do HP2 já pronta junto com os outros jogos.

## 3. Toda semana

Com a conta Apple grátis, os apps instalados pelo SideStore expiram em 7 dias.
Abra o SideStore e toque em **Refresh** (com o Wi-Fi ligado e o LocalDevVPN
conectado) antes de vencer. Se vencer, nada se perde: é só renovar e abrir de
novo.

## 4. Atualizar o Portkey

Cada vez que uma compilação nova termina no GitHub, ela vira uma release e a
fonte do SideStore é atualizada. O SideStore mostra a atualização; é só tocar
para atualizar. Seus jogos e saves continuam.

## 5. Continuar melhorando o Portkey sem computador

- As compilações já acontecem na nuvem, no
  [GitHub Actions](https://github.com/felipeghiraldelli/Portkey/actions).
- Para pedir mudanças ao Claude sem computador, use o **Claude Code na web**
  (claude.ai/code) pelo navegador do iPad, ligado ao repositório
  `felipeghiraldelli/Portkey`.
- Os logs de cada tentativa de jogo ficam na pasta `logs` do Portkey (app
  Arquivos); envie o arquivo mais recente na conversa.

## O que tem no Portkey além do Madeira

- Perfis por jogo (`app/Madeira/GameRecommendations.swift`, lista
  `portkeyGames`), reconhecidos pelo nome do programa.
- Arquivos por jogo colocados ao lado do programa antes de abrir
  (`app/Madeira/portkey-game-files/`, `PortkeyGameFiles.swift`): para o HP3, o
  d3d8to9 (BSD-2-Clause) e o cnc-ddraw (MIT).
- Wine do fork `felipeghiraldelli/wine` (branch `portkey/opengl-wow64-teb`): o
  OpenGL de 32 bits inicia sem cair.
- DXMT do fork `felipeghiraldelli/dxmt` (branch `portkey/present-16bit-layer`):
  jogos com tela de 16 bits não derrubam o app.
- Publicação automática: `.github/workflows/portkey-publish.yml` e
  `tools/portkey/make-source.py`.
