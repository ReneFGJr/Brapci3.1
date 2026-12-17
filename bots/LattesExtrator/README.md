# LattesExtrator

O LattesExtrator solicita um currículo ao serviço SOAP do CNPq pelo método `getCurriculoCompactado`. Informe o **ID Lattes de 16 dígitos**, preservando os zeros à esquerda. O resultado é um arquivo ZIP. A descompactação fica a cargo de quem recebe o arquivo.

Escolha uma das duas implementações independentes.

| Uso | Entrada | Saída |
| --- | --- | --- |
| [Python](#python) para terminal ou automação | `python app.py 5900345665779424` | Arquivo local em `_lattes/lattes_5900345665779424.zip` |
| [PHP](#php) para navegador ou integração HTTP | `GET /index.php?q=5900345665779424` | Download de `lattes5900345665779424.zip` |

Os exemplos usam o ID de demonstração de [Python/app.py](Python/app.py). Substitua-o pelo ID que deseja consultar. Execute os comandos a partir de `bots/LattesExtrator`, salvo indicação em contrário.

## Antes de começar

- Para uma nova consulta, a máquina que executa o extrator precisa alcançar o [WSDL do CNPq](http://servicosweb.cnpq.br/srvcurriculo/WSCurriculo?wsdl) e ter acesso ao serviço. A autorização de entrada do PHP é independente do acesso ao CNPq.
- O usuário do processo precisa conseguir criar e gravar arquivos na pasta de cache. As duas implementações funcionam sem banco de dados.
- Ambos os programas usam o endereço HTTP configurado no código. Restrinja o acesso aos currículos e aos arquivos armazenados.

## Python

### Instalar no Windows com PowerShell

Use Python 3 com `venv` e `pip`. Crie o ambiente na própria máquina. Se já houver uma pasta `.venv` de outro computador, use outro nome nos comandos.

```powershell
Set-Location M:\Projetos\Brapci3.1\bots\LattesExtrator\Python
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py 5900345665779424
```

Se o Python estiver disponível pelo iniciador `py`, use `py -3 -m venv .venv` no segundo comando. A chamada direta ao executável do ambiente dispensa a ativação no PowerShell.

### Instalar no Linux ou macOS

```bash
cd Python
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py 5900345665779424
```

No Debian ou Ubuntu, se faltar o módulo `venv`, instale `python3-venv`. Para sair do ambiente ativado, execute `deactivate`.

O arquivo [requirements.txt](Python/requirements.txt) inclui Zeep, Requests, FastAPI e Uvicorn. O programa atual executa pela linha de comando e usa Zeep e Requests para a consulta SOAP. Não é necessário subir um servidor Python.

### Conferir a execução

O programa mostra o destino em `[INFO]`. Em uma nova consulta, valida a integridade do ZIP, grava um arquivo temporário e substitui o destino após a gravação. A mensagem `[OK]` indica sucesso e `[CACHE]` indica reaproveitamento do arquivo.

No diretório `Python`, com o ambiente ativado, confira o conteúdo e teste a integridade do ZIP.

```bash
python -m zipfile -l ../_lattes/lattes_5900345665779424.zip
python -m zipfile -t ../_lattes/lattes_5900345665779424.zip
```

No PowerShell, substitua `python` por `.\.venv\Scripts\python.exe` se o ambiente estiver desativado.

| Código de saída | Significado |
| --- | --- |
| 0 | ZIP gravado ou recuperado do cache |
| 1 | Quantidade incorreta de argumentos |
| 2 | Falha SOAP retornada pelo serviço (`[SOAP_ERROR]`) |
| 3 | ID inválido, erro de conexão, resposta vazia, ZIP inválido ou outra falha (`[ERROR]`) |

Consulte `$LASTEXITCODE` no PowerShell ou `echo $?` no Bash imediatamente após a execução. Para testar a validação sem consultar o CNPq, execute `python app.py 123`. O código esperado é 3.

## PHP

### Preparar o ambiente

Instale PHP com a extensão SOAP. Para o teste local, use o PHP de linha de comando. No Debian ou Ubuntu, execute os comandos abaixo.

```bash
sudo apt update
sudo apt install php-cli php-soap curl unzip
```

No Windows, confira o arquivo de configuração em uso com `php --ini` e habilite `extension=soap` no `php.ini` correspondente. Se usar Apache, confira também a configuração do PHP carregado pelo servidor e reinicie o serviço após a alteração.

Verifique se a classe `SoapClient` está disponível.

```bash
php -v
php -r "var_dump(class_exists('SoapClient'));"
```

O segundo comando deve exibir `bool(true)`.

### Executar localmente

A partir da pasta `bots/LattesExtrator`, inicie o servidor de desenvolvimento em uma porta local livre.

```bash
cd PHP
php -S 127.0.0.1:8080 index.php
```

Mantenha o terminal aberto e acesse [o exemplo de download](http://127.0.0.1:8080/index.php?q=5900345665779424). Use `127.0.0.1` porque a função `auth()` de [PHP/index.php](PHP/index.php) verifica o endereço IPv4 de origem. Encerre com `Ctrl+C`.

Em outro terminal Bash, teste a resposta. O primeiro comando deve retornar HTTP 400 por falta de `q`. O segundo salva a resposta em um arquivo temporário para conferir o formato antes de renomeá-lo.

```bash
curl -i 'http://127.0.0.1:8080/index.php'
curl -sS -D - -o curriculo.tmp 'http://127.0.0.1:8080/index.php?q=5900345665779424'
unzip -t curriculo.tmp && mv curriculo.tmp lattes5900345665779424.zip
```

Em caso de sucesso, o servidor envia `Content-Type: application/zip` e `Content-Disposition: attachment`. Falhas de autorização ou SOAP podem retornar JSON mesmo com HTTP 200. Se o teste de integridade falhar, examine o tipo de conteúdo e a mensagem recebida.

### Configurar o Apache no Debian ou Ubuntu

O arquivo [cyracris-default.conf](PHP/cyracris-default.conf) usa a porta **1000** e a raiz `/data/CyraCRIS/webService`. O exemplo abaixo usa Apache com PHP integrado e o usuário `www-data`. Ajuste os caminhos se a instalação for diferente.

1. A partir de `bots/LattesExtrator`, instale os componentes, publique o script e crie o cache com permissão de escrita para o serviço.

   ```bash
   sudo apt install apache2 libapache2-mod-php php-soap
   sudo install -d -m 0755 /data/CyraCRIS/webService
   sudo install -m 0644 PHP/index.php /data/CyraCRIS/webService/index.php
   sudo install -d -o www-data -g www-data -m 0750 /data/CyraCRIS/webService/_lattes
   sudo install -m 0644 PHP/cyracris-default.conf /etc/apache2/sites-available/cyracris-default.conf
   ```

2. Em `/etc/apache2/ports.conf`, adicione `Listen 127.0.0.1:1000` para uso local, se ainda não houver uma diretiva para essa porta. Para acesso pela rede, ajuste a interface e as restrições de origem conforme o ambiente.

3. Antes de habilitar o site, edite a cópia em `/etc/apache2/sites-available/cyracris-default.conf`. Dentro de `<VirtualHost *:1000>`, substitua o bloco `<Directory>` original pelos blocos abaixo. Eles restringem o acesso local e impedem o download direto do cache pelo Apache.

   ```apache
   <Directory /data/CyraCRIS/webService/>
       Options -Indexes
       AllowOverride None
       Require local
   </Directory>

   <Directory /data/CyraCRIS/webService/_lattes/>
       Require all denied
   </Directory>
   ```

4. Habilite o site, valide a configuração e recarregue o Apache se o teste passar.

   ```bash
   sudo a2ensite cyracris-default.conf
   sudo apache2ctl configtest && sudo systemctl reload apache2
   ```

5. Repita o teste de download em `http://127.0.0.1:1000/index.php?q=5900345665779424`. O servidor de desenvolvimento da porta 8080 pode ficar desligado.

**Antes de permitir acesso externo**, revise a configuração do Apache e a função `auth()`. O PHP compara os prefixos de texto `127.` e `143.54` de `REMOTE_ADDR`. A implementação exige `q`, mas não valida os 16 dígitos como o Python. Valide esse parâmetro antes de usá-lo em nomes de arquivo e desative `display_errors` e `display_startup_errors` no script publicado para evitar que avisos sejam enviados junto com o ZIP.

## Cache e diagnóstico

As duas versões reutilizam arquivos com menos de **30 dias**, contados pela data de modificação. O primeiro acesso após esse prazo tenta obter uma nova cópia. Os caches são independentes.

| Implementação | Caminho nos exemplos | Verificação antes de reutilizar |
| --- | --- | --- |
| Python | `_lattes/lattes_<ID>.zip`, na raiz do LattesExtrator | Idade e reconhecimento do formato ZIP |
| PHP local | `PHP/_lattes/lattes<ID>.zip` | Existência e idade |
| PHP no Apache | `/data/CyraCRIS/webService/_lattes/lattes<ID>.zip` | Existência e idade |

O Python resolve o caminho a partir de `app.py`. O PHP usa `_lattes` relativo ao diretório de trabalho. Para renovar um único currículo antes do prazo, mova o ZIP correspondente para uma pasta privada fora do cache e repita a consulta.

| Sintoma | O que conferir |
| --- | --- |
| `ModuleNotFoundError: zeep` | Instale os requisitos usando o mesmo Python que executa `app.py`. |
| `Class "SoapClient" not found` | Confira a extensão SOAP no PHP que atende à requisição. |
| `Access from this IP ... is not authorized` | Confira a origem vista pelo PHP. O valor `500` nesse JSON é um código da aplicação. |
| `SOAP_ERROR` ou tempo esgotado | Confira a conectividade com o WSDL e a autorização do servidor de origem. No Python, os limites configurados são 30 segundos para carregar o WSDL e 120 segundos para a operação. |
| ZIP ausente ou inválido | Confira as permissões da pasta, o espaço em disco e o conteúdo da resposta. O PHP reutiliza arquivos recentes sem validar a integridade. |
