<p align="center">
  <img src="galeria/blaster.svg" width="128">
</p>

<h1 align="center">Blaster - Beta 0.4</h1>
<p align="center"><b>O gerenciador de combos de controle de videogame para Linux</b></p>

![Print do Blaster](galeria/screenshot.png)

## Índice

- [O que é o Blaster?](#o-que-é-o-blaster)
- [Requisitos](#requisitos)
- [Como instalar](#como-instalar)
- [Como atualizar](#como-atualizar)
- [Como desinstalar](#como-desinstalar)
- [Como usar o Blaster](#como-usar-o-blaster)
- [Comandos da Lista da Comunidade e suas dependências](#comandos-da-lista-da-comunidade-e-suas-dependências)
- [Perguntas frequentes e esclarecimentos](#perguntas-frequentes-e-esclarecimentos)
- [Solução de problemas](#solução-de-problemas)
- [Segurança e privacidade](#segurança-e-privacidade)
- [Como contribuir](#como-contribuir)
- [Licença e uso livre](#licença-e-uso-livre)

---

## O que é o Blaster?

O Blaster é um gerenciador de atalhos que utiliza diretamente combos de controles de videogame. O principal motivador da criação do Blaster foi a falta de programas simples para a criação de atalhos que utilizam meramente botões do gamepad. A maioria das soluções existentes apenas traduz botões do gamepad para teclado, o que pode conflitar com jogos de PC. Outras soluções podem ser desnecessariamente complexas para algo simples, tipo fechar seus jogos com um combo.

O Blaster vem para simplificar esse tipo de trabalho com uma interface intuitiva e amigável, onde você pode simplesmente abrir o programa e já sair criando seus combos.

Ele é composto por duas partes:

- **A interface (Blaster):** onde você cria e edita seus atalhos.
- **O daemon (o "motor"):** um processo que roda em segundo plano, escuta o controle e executa os comandos. **Ele funciona mesmo com a interface fechada.**

## Requisitos

- Linux com ambiente gráfico, X11 ou Wayland.
- Um controle que o Linux reconheça como gamepad (USB, Bluetooth ou receptor 2.4 GHz).
- Acesso de administrador (`sudo`) para instalar.
- `git`, caso você prefira instalar pelo terminal (opcional, existe a alternativa do ZIP).

**Distros com instalação automática de dependências:**

| Família | Exemplos | Gerenciador |
|---|---|---|
| Debian | Debian, Ubuntu, Linux Mint | `apt` |
| Fedora | Fedora, RHEL e derivadas | `dnf` |
| Arch | Arch, Manjaro | `pacman` |

Em outras distros, o instalador avisa que não reconheceu o sistema e segue copiando os arquivos, então você precisa instalar as dependências manualmente: `python3`, `PyQt6`, `python-evdev`, `libnotify` (fornece o `notify-send`) e `xdg-utils`. Opcionais: `playerctl` e o suporte a Wayland do Qt6 (`qt6-wayland`).

## Como instalar

Para instalar o Blaster é simples. Abra um terminal e cole este código:

```
git clone https://github.com/MrDeltaMan/Blaster
cd Blaster
./install.sh
```

Alternativamente, você também pode ir no topo deste repositório, clicar em **Code** e depois **Download ZIP**. Na sua pasta de downloads, você terá o repositório zipado: basta extrair no seu lugar de preferência e abrir a pasta que vier.

Dentro dela, através do seu gerenciador de arquivos, clique com o botão direito em um espaço vazio e escolha "Abrir no terminal" ou equivalente.

E então rode o comando:

```
./install.sh
```

> Se aparecer "Permissão negada", rode `bash install.sh` (ou `chmod +x install.sh` e tente de novo).

Em ambos os casos, você será instruído a digitar sua senha, a mesma que você utiliza para entrar no computador. Isso ocorre porque o instalador tem que adicionar arquivos em pastas do sistema. Enquanto você digita a senha, nada aparece na tela; isso é normal, basta digitar e apertar Enter.

O instalador pega tudo que o Blaster precisa para funcionar e copia os arquivos para os lugares certos. Se o seu usuário ainda não puder ler o controle, ele vai perguntar se pode adicioná-lo ao grupo `input`. Digite "S" e pressione Enter (apertar só Enter também vale como "sim"). Sem isso, o Blaster pode não enxergar seu controle. Veja mais detalhes em [Segurança e privacidade](#segurança-e-privacidade).

Após a instalação, digite "Blaster" no seu menu de aplicativos e abra o programa uma primeira vez. Isso é necessário para registrar o motor do Blaster (o daemon) na inicialização do sistema. Ao abrir pela primeira vez, ele vai te avisar que o daemon foi adicionado à inicialização e que agora é preciso reiniciar o computador para funcionar. Faça exatamente isso: reinicie seu computador. (Esse mesmo reinício também ativa a permissão do grupo `input`, então basta reiniciar uma vez.)

Após isso, o Blaster estará funcionando perfeitamente. Lembre-se de que, depois de ligar o computador, o daemon pode levar alguns segundos (cerca de 15) para ficar pronto.

### Opções do instalador

| Comando | O que faz |
|---|---|
| `./install.sh` | Instala (ou atualiza) o Blaster |
| `./install.sh --yes` ou `-y` | Instala sem fazer perguntas (assume "sim") |
| `./install.sh --uninstall` | Remove o Blaster (mantém seus atalhos) |
| `./install.sh --help` | Mostra um resumo de uso |

## Como atualizar

Atualizar é só rodar o instalador de novo com os arquivos novos: ele sobrescreve o programa e **mantém todos os seus atalhos e configurações** (que ficam em `~/.config/blaster`).

**Se você instalou com `git clone`:**

```
cd Blaster
git pull
./install.sh
```

Se não houver novidades, o `git pull` avisa que já está atualizado.

**Se você instalou pelo ZIP:**

1. Baixe o ZIP novamente em **Code → Download ZIP**.
2. Extraia, abra um terminal dentro da pasta nova e rode `./install.sh`.
3. Depois, se quiser, apague a pasta antiga.

**Depois de atualizar, reinicie o daemon.** O instalador troca os arquivos, mas o daemon que já estava rodando continua com o código antigo na memória. Você tem duas opções:

- **Mais simples:** reinicie o computador (ou saia da sessão e entre de novo).
- **Sem reiniciar:** rode os comandos abaixo e feche e abra o Blaster para carregar a interface nova:

```
pkill -f /opt/Blaster/daemon.py
nohup python3 /opt/Blaster/daemon.py >/dev/null 2>&1 &
```

Quer uma instalação totalmente limpa? Rode `./install.sh --uninstall` e depois `./install.sh`. Seus atalhos continuam guardados.

> Se você editou arquivos dentro de `/opt/Blaster` na mão, eles serão sobrescritos na atualização.

## Como desinstalar

Abra um terminal na mesma pasta do instalador e digite o comando:

```
./install.sh --uninstall
```

Isso encerra o Blaster e o daemon, e remove os arquivos do programa, o comando `blaster`, a entrada no menu e a inicialização automática do daemon.

Seus atalhos estarão todos salvos caso queira reinstalar o Blaster posteriormente (ficam em `~/.config/blaster`).

Se quiser apagar **tudo**, inclusive seus atalhos e logs:

```
rm -rf ~/.config/blaster
```

O desinstalador não remove seu usuário do grupo `input`. Se quiser desfazer isso também:

```
sudo gpasswd -d $USER input
```

## Como usar o Blaster

Não é difícil usar o Blaster, ele foi desenhado para ser intuitivo e simples, mas caso fique alguma dúvida, esse é o manual oficial:

O Blaster tem 3 abas:

- **Gerenciador:** é onde o programa abre, e é nela que você monta os combos.
- **Lista da Comunidade:** uma lista com comandos prontos, que podem ser ampliados pela própria comunidade.
- **Debug:** permite ver o que o Blaster está fazendo, o status do daemon e os erros, para verificar se algo está fora do lugar.

### Conectando o controle

No topo da tela você verá uma barra escrita "Selecione um dispositivo...", ao lado de um botão "Atualizar lista" e do status do Blaster, que muito provavelmente estará como "Nenhum controle selecionado". Essa é a conexão do controle.

Clique na barra para abrir as opções de controles conectados. Caso seu controle não apareça, tente "Atualizar lista" e abra de novo.

Quando o controle aparecer, isto é, confirmando que você conectou o controle ao seu computador, clique no nome dele. Se tudo der certo, o status mudará de vermelho para verde e dirá qual controle está "escutando".

> **Dica:** se o mesmo controle aparecer duas vezes, prefira a opção marcada com ✨ e `[by-id]`. Ela é um endereço estável, que continua valendo mesmo depois de reiniciar o PC ou reconectar o controle. A opção com 🎮 usa um número (`/dev/input/eventX`) que pode mudar.

Sua escolha fica salva: nas próximas vezes o Blaster já abre com o controle selecionado e o daemon sabe qual controle escutar.

### Criando atalhos

Embaixo da tela você terá boa parte do espaço dividida em duas colunas:

- **Atalhos mapeados:** lista todos os atalhos salvos, com nome, cooldown e combo. Há uma barra de busca no topo para filtrar por nome, comando ou botões.
- **Configuração do atalho:** exibe as configurações do atalho atual.

Você obviamente encontrará a primeira coluna completamente vazia, pois não há atalhos salvos ainda. Então você precisa ir na segunda coluna para criar seu primeiro atalho.

O que você preenche em cada campo?

- **Nome do atalho:** aqui você pode colocar literalmente qualquer coisa, mas é sensato colocar um nome descritivo, que você consiga lembrar depois.
- **Combo:** aqui começa a mágica. Com o controle conectado, clique em "Gravar combo" e então aperte a combinação de botões da sua preferência. Tendo o combo gravado, clique em "Parar gravação". Agora o atalho estará associado a esse combo.
- **Cooldown:** é o tempo mínimo, em segundos, que o Blaster espera antes de disparar o **mesmo comando** de novo. É importante para não acabar "spammando" o comando e travar o PC. Por padrão vem em 0,40 s (400 milissegundos), com mínimo de 0,01 s e máximo de 5 s.
- **Comando do terminal:** é o comando que o Linux precisa executar para que a função que você quer aconteça. Caso tenha desconhecimento de comandos no Linux, relaxa: a aba Lista da Comunidade te dá uma ajuda com isso. Se nem mesmo o que você quer estiver na lista, consulte a internet ou seu agente de IA favorito para ajudar a criar um comando. **Sempre teste o comando em um terminal antes de associá-lo ao combo**, para ver se funciona.

Com os campos preenchidos, clique em "Salvar atalho". Ele aparecerá na lista de atalhos mapeados e **já passa a valer na hora**, sem precisar reiniciar nada.

Selecionando um atalho salvo, você poderá fazer três coisas:

- Clicando em "Deletar atalho selecionado", ele apaga o atalho permanentemente (com uma confirmação antes).
- Alterando os campos e clicando em "Atualizar atalho", ele será modificado, substituindo a configuração anterior.
- Clicando em "Cancelar edição", você simplesmente mantém o atalho como estava.

### Como os combos funcionam (leia isto!)

- **O combo é uma combinação de botões segurados ao mesmo tempo.** A ordem em que você apertou na hora de gravar não importa, e não existem "sequências" (apertar A, depois B).
- **Botões extras não atrapalham.** Se o combo é `A + B` e você estiver segurando `A + B + X`, o atalho dispara do mesmo jeito.
- **Por causa disso, cuidado com combos que contêm outros.** Se você tem um atalho no combo `A` e outro no combo `A + B`, apertar `A + B` dispara os dois. Evite repetir combos ou criar combos que sejam "parte" de outros.
- **Os nomes dos botões** aparecem como o Linux os enxerga, por exemplo `GATILHO_DIREITO + BTN_TR + BTN_B`. O nome exato pode variar conforme o controle, e o Blaster mostra exatamente o que o seu controle enviou. Os gatilhos aparecem como `GATILHO_ESQUERDO` / `GATILHO_DIREITO` e o direcional como `DPAD_UP`, `DPAD_DOWN`, `DPAD_LEFT` e `DPAD_RIGHT`.
- **Apenas botões, D-pad e gatilhos contam.** Mexer os analógicos (sticks) não faz parte dos combos.
- **O Blaster só escuta, não "rouba" os botões.** O jogo continua recebendo normalmente tudo que você aperta. Por isso, escolha combos que você não usa no jogo (ou use a Catraca, descrita abaixo).

### Função Catraca (pausar todos os atalhos)

A Catraca é um comando especial, `blaster://toggle_catraca`, que **pausa ou retoma todos os atalhos** de uma vez. É útil para jogos que usam os mesmos botões dos seus combos.

Para usar, vá na Lista da Comunidade, injete o comando da Catraca e grave um combo para ele. Ao acionar, o Blaster envia uma notificação do sistema ("Atalhos CONGELADOS 🔒" ou "Atalhos ATIVADOS 🔓"). Detalhes importantes:

- O combo da própria Catraca continua funcionando mesmo quando tudo está pausado, para você poder destravar.
- O estado fica só na memória: reiniciar o daemon ou o computador volta tudo para "ativado".
- Mantenha o cooldown padrão (ou maior) nesse atalho para ele não alternar várias vezes seguidas.
- A notificação depende do `notify-send` (pacote `libnotify`), que o instalador já cuida de instalar.

### Aba Lista da Comunidade

Esta aba tem como propósito permitir a criação de atalhos sem a necessidade de digitar os comandos propriamente ditos, com opções que funcionam no X11 e no Wayland (cada item indica o ambiente recomendado). Basta selecionar um dos comandos da lista e clicar em "Injetar comando selecionado no Construtor de Atalhos".

Fazendo isso, o Blaster volta para a aba do Gerenciador, e agora os campos de nome e comando estarão preenchidos, bastando gravar o combo e salvar o atalho.

Alguns comandos dependem de programas que o instalador não instala. Veja a [tabela abaixo](#comandos-da-lista-da-comunidade-e-suas-dependências).

### Aba Debug

É uma ferramenta para usuários um pouco mais avançados. Ela mostra:

- Se o **daemon está rodando** ("● Daemon rodando em segundo plano") ou parado.
- Tudo que o daemon registra em tempo real: conexões ao controle, comandos executados, avisos e erros. As cores ajudam: verde para comando executado, azul para controle conectado, laranja para avisos e vermelho para erros.

Clicando em "Limpar tela", ele limpa o log exibido no Blaster (sem apagar o arquivo). Clicando em "Abrir arquivo de log", ele abre o log completo do daemon, caso precise consultar algo. O arquivo fica em `~/.config/blaster/daemon.log`.

## Comandos da Lista da Comunidade e suas dependências

O instalador instala o `playerctl` (opcional). Para os demais, você precisa ter o programa no seu sistema. Os nomes dos pacotes podem variar conforme a distro.

| Comando | Precisa de | Observações |
|---|---|---|
| `playerctl ...` | `playerctl` | Instalado pelo instalador (opcional). |
| `wpctl ...` | PipeWire + WirePlumber | Já vem na maioria das distros recentes. |
| `pactl ...` | PulseAudio ou `pipewire-pulse` | Alternativa legada ao `wpctl`. |
| `ydotool ...` | `ydotool` e o serviço `ydotoold` rodando | Para Wayland. Precisa de permissão para o `/dev/uinput`. O instalador **não** configura isso. |
| `wmctrl ...` | `wmctrl` | Somente X11. |
| `unclutter` | `unclutter` | Somente X11. |
| `steam steam://open/bigpicture` | Steam instalada | |
| `flatpak run org.pegasus_frontend.Pegasus` | Flatpak + Pegasus instalados | |
| `nemo` | Nemo | Padrão do Cinnamon/Linux Mint. Em outros ambientes, troque pelo seu gerenciador de arquivos (`nautilus`, `dolphin`...). |
| `gnome-system-monitor` | GNOME System Monitor | Troque pelo equivalente do seu ambiente, se necessário. |

## Perguntas frequentes e esclarecimentos

**O Blaster precisa ficar aberto para os atalhos funcionarem?**
Não. Quem executa os atalhos é o daemon, que roda em segundo plano desde que o computador liga. A interface só serve para criar e editar.

**Preciso reiniciar depois de criar ou editar um atalho?**
Não. O daemon percebe a mudança no arquivo de configuração e recarrega sozinho.

**Ele "rouba" os botões do controle dos meus jogos?**
Não. O Blaster apenas escuta os botões, e o jogo continua recebendo tudo normalmente. Escolha combos que não atrapalhem o jogo ou use a Catraca.

**Funciona com mais de um controle ao mesmo tempo?**
Não, um por vez (o controle escolhido na barra do topo).

**E se o controle desconectar?**
O daemon tenta reconectar automaticamente, primeiro pelo caminho salvo e depois procurando pelo nome do último controle usado.

**Funciona no Windows ou macOS?**
Não. O Blaster é feito exclusivamente para Linux.

**Posso fazer sequências (apertar A, depois B)?**
Ainda não. Os combos são sempre botões segurados ao mesmo tempo.

**Os comandos rodam como administrador?**
Não, rodam com as permissões do **seu usuário**. Por isso, não use `sudo` nos comandos (não haveria como digitar a senha).

**Por que meu comando não mostra erro nenhum quando falha?**
A saída dos comandos é descartada. Se algo não funciona, teste o comando em um terminal para ver a mensagem de erro. A aba Debug mostra se o Blaster **disparou** o comando, mas não o que o comando respondeu.

**Onde ficam meus dados?**
Tudo fica em `~/.config/blaster/`: `blaster_config.json` (atalhos e controle escolhido) e `daemon.log` (log). Para fazer backup ou levar seus atalhos para outro PC, copie o `blaster_config.json` e, no outro PC, abra o Blaster e selecione o controle de novo.

**Quais controles funcionam?**
Em teoria, qualquer controle que o Linux reconheça como gamepad. O Blaster ignora as "interfaces fantasmas" de teclado/mouse que alguns receptores 2.4 GHz criam. Atenção: o reconhecimento dos gatilhos analógicos foi pensado para controles no estilo Xbox, e em outros modelos (como os de PlayStation) os gatilhos podem se comportar diferente. Se tiver problemas, abra uma issue contando o modelo.

## Solução de problemas

| Sintoma | O que fazer |
|---|---|
| "Permissão negada" ao rodar o instalador | Rode `bash install.sh` ou `chmod +x install.sh`. |
| O controle não aparece na lista | Confirme que ele está conectado e clique em "Atualizar lista". Verifique se você reiniciou/relogou depois de entrar no grupo `input` (`id -nG` deve listar `input`). Veja se o Linux o enxerga com `ls /dev/input/by-id/`. |
| Aba Debug mostra "Daemon parado" | Reinicie o computador. Confirme que existe ao menos um atalho salvo e um controle selecionado (sem atalhos o daemon fica em espera). Verifique se o arquivo `~/.config/autostart/blaster_daemon.desktop` existe. Para iniciar na mão: `nohup python3 /opt/Blaster/daemon.py >/dev/null 2>&1 &`. |
| O atalho não dispara | Veja na aba Debug se aparece "Executando atalho". Se aparecer, o problema é o **comando**: teste-o no terminal. Se não aparecer, confira se a Catraca não está pausando tudo, se o combo está certo e se o cooldown não está alto demais. |
| Logo depois de ligar o PC nada funciona | É normal esperar uns 15 segundos após o login, o daemon aguarda o ambiente gráfico estabilizar. |
| Comandos `ydotool` não fazem nada | Garanta que o serviço `ydotoold` está rodando e que seu usuário tem permissão no `/dev/uinput`. |
| A notificação da Catraca não aparece | Verifique se o `notify-send` está instalado (pacote `libnotify-bin` ou `libnotify`). |
| A interface abre com problema visual no Wayland | Force o modo X11 abrindo com: `QT_QPA_PLATFORM=xcb blaster` |

Se nada resolver, [abra uma issue](https://github.com/MrDeltaMan/Blaster/issues) com as informações pedidas na seção de contribuição.

## Segurança e privacidade

- **Grupo `input`:** para ler o controle, o usuário precisa estar no grupo `input`. Esse grupo dá acesso de leitura a **todos** os dispositivos de entrada do computador, inclusive o teclado. O Blaster só escuta o controle escolhido (para montar a lista de dispositivos ele apenas consulta as capacidades de cada um, sem ler seus eventos), e o código é aberto para você conferir. Mesmo assim, se você não se sentir confortável, não aceite a pergunta do instalador, ciente de que o Blaster talvez não enxergue seu controle.
- **Comandos:** cada atalho executa um comando de terminal com as suas permissões. Nunca cole comandos que você não entende ou não confia. Eles ficam em texto puro no `blaster_config.json`.
- **Internet:** o código do Blaster não faz nenhuma conexão de rede. A Lista da Comunidade é uma lista fixa dentro do próprio programa, não é baixada de lugar nenhum. A única coisa que usa a internet é o gerenciador de pacotes da sua distro, durante a instalação das dependências.
- **Sem garantias:** o Blaster executa comandos no seu sistema, então use com responsabilidade. Ele é fornecido "como está", sem garantia de qualquer tipo.

## Como contribuir

Toda ajuda é bem-vinda, de qualquer tamanho: corrigir um erro de digitação no README, sugerir uma ideia, adicionar um comando à Lista da Comunidade ou mexer no código.

### Formas de contribuir

- **Reportar bugs:** abra uma [issue](https://github.com/MrDeltaMan/Blaster/issues).
- **Sugerir ideias** e melhorias, também por issue.
- **Adicionar comandos à Lista da Comunidade** (veja abaixo, é a forma mais fácil de começar).
- **Melhorar a documentação** ou testar em outras distros e controles.
- **Corrigir bugs ou criar funções novas** no código.

### Como reportar um bug

Inclua, se possível:

1. Sua distro e versão: `cat /etc/os-release`
2. Tipo de sessão (X11 ou Wayland): `echo $XDG_SESSION_TYPE`
3. Modelo do controle e como ele conecta (USB, Bluetooth, receptor 2.4 GHz).
4. O que você fez, o que esperava e o que aconteceu.
5. As últimas linhas do log (`~/.config/blaster/daemon.log` ou a aba Debug). Revise antes de colar, caso haja algo pessoal.

### Como o projeto é organizado

| Arquivo | Função |
|---|---|
| `main.py` | Interface (PyQt6) e a Lista da Comunidade (`COMANDOS_COMUNIDADE`). |
| `daemon.py` | O motor em segundo plano: lê o controle e executa os comandos. |
| `install.sh` | Instalador, atualizador e desinstalador multi-distro. |
| `blaster.svg` | Ícone do programa. |

A interface e o daemon **não conversam diretamente**. Eles se comunicam por arquivos:

- **`~/.config/blaster/blaster_config.json`:** a interface escreve, o daemon lê (e recarrega sozinho quando o arquivo muda).
- **`~/.config/blaster/daemon.log`:** o daemon escreve, a aba Debug acompanha como um `tail -f`.
- **Socket abstrato `\0blaster_daemon_lock`:** garante que só exista um daemon rodando, e a interface o usa para saber se ele está ativo.

Formato do arquivo de configuração:

```json
{
    "gamepad_path": "/dev/input/by-id/usb-...-event-joystick",
    "atalhos": [
        {
            "nome": "Aumentar volume",
            "combo": ["BTN_TR", "DPAD_UP"],
            "comando": "wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+",
            "cooldown": 0.2
        }
    ]
}
```

### Rodando o projeto para desenvolver

Instale as dependências (rodar o `./install.sh` uma vez já resolve) e depois execute direto da pasta do projeto:

```
python3 main.py      # interface
python3 daemon.py    # daemon (em outro terminal: os logs aparecem na tela)
```

Dois cuidados:

- Se o daemon instalado já estiver rodando, o `daemon.py` da sua pasta encerra na hora (só pode haver uma instância). Rode antes: `pkill -f daemon.py`
- Ao abrir o `main.py` pela primeira vez, o Blaster cria o arquivo `~/.config/autostart/blaster_daemon.desktop` apontando para **a pasta onde ele está**. Se você estiver testando de uma pasta de desenvolvimento, apague esse arquivo depois (ou rode o `./install.sh` para apontar para `/opt/Blaster`).

### Fluxo de contribuição

1. Faça um **fork** do repositório no GitHub.
2. Clone o seu fork e crie uma branch:
   ```
   git clone https://github.com/SEU_USUARIO/Blaster
   cd Blaster
   git checkout -b minha-melhoria
   ```
3. Faça suas alterações e teste.
4. Faça o commit com uma mensagem clara e envie:
   ```
   git add .
   git commit -m "Descreva o que mudou"
   git push origin minha-melhoria
   ```
5. No GitHub, abra um **Pull Request** explicando o que você mudou e por quê.

### Boas práticas

- Mantenha as mudanças focadas: um Pull Request por assunto.
- O projeto usa português (nomes, comentários e mensagens). Siga o padrão do código existente.
- Mantenha a compatibilidade com **X11 e Wayland** e com as três famílias de distro do instalador.
- Evite adicionar dependências novas sem necessidade. Se adicionar, atualize o `install.sh` e a seção de requisitos deste README.
- Se criar arquivos novos que precisam ser instalados, inclua-os na lista `ARQUIVOS` e na etapa de cópia do `install.sh`.
- Antes de enviar, faça uma checagem rápida:
  ```
  python3 -m py_compile main.py daemon.py
  bash -n install.sh
  ```
  e teste de verdade com um controle: gravar combo, salvar, disparar o atalho, editar e apagar.

### Adicionando um comando à Lista da Comunidade

Edite a lista `COMANDOS_COMUNIDADE` no começo do `main.py` e acrescente um item no formato abaixo, dentro da seção que fizer mais sentido (mídia, áudio, janelas, utilitários...):

```python
{
    "comando": "playerctl play-pause",
    "descricao": "Reproduzir/Pausar música ou vídeo em segundo plano (Spotify, VLC, Navegador, etc.).",
    "ambiente": "Universal (X11 / Wayland)"
},
```

Antes de enviar, confira:

- O comando **foi testado** por você, em um terminal e depois como atalho.
- O campo `ambiente` está correto (`X11`, `Wayland` ou `Universal`).
- A descrição está em português e diz claramente o que o comando faz.
- Não usa `sudo`, não apaga arquivos e não baixa nem executa código da internet.
- Se depender de um programa que o instalador não instala, adicione uma linha na tabela de [dependências](#comandos-da-lista-da-comunidade-e-suas-dependências) deste README.

## Licença e uso livre

O Blaster é software livre e o código é **100% aberto**. Você pode usar, copiar, estudar, modificar e redistribuir como quiser, inclusive criar a sua própria versão do Blaster (um fork) e levá-la para onde achar melhor, sem precisar pedir permissão.

Me dar crédito é meramente uma cortesia, nada obrigatório, mas que eu fico muito grato. Se quiser fazer isso, um link para o repositório original já basta: https://github.com/MrDeltaMan/Blaster

Dois avisos honestos:

- **Sem garantia:** o programa é fornecido "como está", e o uso é por sua conta e risco.
- **Dependências têm as próprias licenças:** o Blaster usa bibliotecas de terceiros, como o PyQt6 (licenciado sob GPLv3 ou licença comercial). Se for distribuir uma versão modificada, vale conferir as licenças das dependências que ela usa.
