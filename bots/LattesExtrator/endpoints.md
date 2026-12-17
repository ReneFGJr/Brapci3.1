# EndPoint CNPq
URL: http://servicosweb.cnpq.br/srvcurriculo/WSCurriculo?wsdl

- WSCurriculo_getDataAtualizacaoCV":
<part name="id" type="xsd:string"/>

# Web Service do CNPq --- Extrator da Plataforma Lattes

## Apresentação

O Extrator da Plataforma Lattes, mantido pelo Conselho Nacional de Desenvolvimento Científico e Tecnológico (CNPq), permite a integração automatizada de currículos com sistemas institucionais, observatórios de pesquisa e sistemas CRIS. O WSCurriculo utiliza SOAP e descreve seu contrato por WSDL. Esta documentação é parcial: o WSDL não pôde ser consultado diretamente em 17/12/2026. As assinaturas e os tipos devem ser validados no ambiente autorizado.

## Endereços e acesso

WSDL: http://servicosweb.cnpq.br/srvcurriculo/WSCurriculo?wsdl

Endpoint SOAP: http://servicosweb.cnpq.br/srvcurriculo/WSCurriculo

Requer habilitação institucional e IP dedicado autorizado pelo CNPq. Recomenda-se HTTPS com certificado validado, quando disponível. Não há confirmação de exigência de API key no contrato SOAP; uma chave de API de um intermediário institucional é um controle distinto.

## getIdentificadorCNPq

Finalidade: localizar o identificador de 16 caracteres do currículo.

Parâmetros documentados: cpf, nomeCompleto e dataNascimento. A obrigatoriedade e o formato SOAP devem ser conferidos no WSDL.

Retorno: identificador Lattes, quando localizado. Armazenar como texto para preservar zeros iniciais.

## getCurriculoCompactado

Finalidade: recuperar o currículo integral disponível para extração.

Parâmetro: id (identificador Lattes).

Retorno: ZIP representado em Base64 no transporte SOAP. Algumas bibliotecas já entregam os bytes decodificados. O ZIP contém o XML curricular. Validar o arquivo antes de processar.

## getCurriculoCompactadoPorUsuario

Finalidade: recuperar o currículo associando a consulta ao login institucional, especialmente em ambientes com IP compartilhado.

Parâmetros descritos em literatura técnica: id e login.

Retorno esperado: currículo compactado. Confirmar disponibilidade e assinatura no WSDL.

## getDataAtualizacaoCV

Finalidade: consultar a última atualização do currículo para permitir sincronização incremental.

Entrada esperada: identificador Lattes.

Retorno: data de atualização. O guia HTTP histórico informa dd/MM/aaaa hh:mm:ss; confirmar o tipo e formato SOAP.

## getOcorrenciaCV

Finalidade: consultar o resultado da extração, incluindo falhas de identificação ou autorização.

Entrada esperada: identificador Lattes; confirmar assinatura SOAP.

Retorno: informação de ocorrência. Não presumir que os códigos do serviço HTTP legado sejam idênticos aos do SOAP.

## Serviços HTTP legados

O guia oficial histórico também descreve os seguintes servlets, distintos das operações SOAP. Base: http://servicosweb.cnpq.br/srvcurriculo/servlet/

ServletID?cpf=00000000000 --- identificação por CPF; alternativa: ServletID?nome=FULANO+DE+TAL&data=dd/MM/yyyy.

ServletDataAtualizacao?id=0000000000000000 --- data de atualização em XML.

ServletZip?id=0000000000000000 --- ZIP contendo XML.

ServletOcorrencia?id=0000000000000000 --- mensagem de ocorrência em XML.

A disponibilidade atual desses servlets não foi testada.

## Códigos de ocorrência do guia HTTP legado

00 --- sucesso; 01 --- CPF ausente; 02 --- nome de estrangeiro ausente; 03 --- nascimento ausente; 04 --- currículo não localizado; 05 --- múltiplos resultados; 06 --- CPF inválido; 07 --- IP não autorizado; 08 --- codRH ausente; 99 --- falha inesperada.

## Fluxo de integração recomendado

1.  Identificar o pesquisador e armazenar o ID Lattes.
2.  Consultar a data de atualização.
3.  Baixar o currículo se ainda não existir localmente ou estiver desatualizado.
4.  Validar o ZIP, extrair o XML e validar sua estrutura conforme o esquema oficial.
5.  Processar e atualizar a base institucional preservando identificadores locais.
6.  Registrar data da coleta, resultado e falhas, sem expor CPF ou credenciais.

Aplicar limites de requisições, retentativas com espera progressiva, controle de acesso, proteção de dados pessoais e as condições de uso do CNPq. Não desabilitar a validação TLS.

## Validação técnica com PHP 8

Executar em servidor autorizado, com a extensão SOAP instalada. O exemplo lista as assinaturas e tipos reais, sem solicitar currículos.

``` php
<?php
$wsdl = 'https://servicosweb.cnpq.br/srvcurriculo/WSCurriculo?wsdl';
try {
    $client = new SoapClient($wsdl, [
        'exceptions' => true,
        'cache_wsdl' => WSDL_CACHE_NONE,
        'connection_timeout' => 15
    ]);
    print_r($client->__getFunctions());
    print_r($client->__getTypes());
} catch (SoapFault $e) {
    echo $e->getMessage();
}
```

## Referências

CNPq. Extração de Currículo: guia histórico. https://memoria.cnpq.br/web/portal-lattes/extracao-de-curriculo

CNPq. Plataforma Lattes. https://lattes.cnpq.br/

IME. Trabalho acadêmico sobre integração com o Extrator Lattes, seção 5.2.2. https://comp.ime.eb.br/graduacao/modules/files/pfcs/2024/PFC-2024-SE9-Bronson_Pamella.pdf

UFRGS. Documento acadêmico com descrição das funcionalidades do Extrator. https://lume.ufrgs.br/bitstream/10183/264257/1/001175781.pdf

Mapeamento de conhecimento em instituições de ensino superior: um estudo de caso na região Centro-Oeste. https://www.academia.edu/179563350/Mapeamento_De_Conhecimento_Em_Instituições_De_Ensino_Superior_Um_Estudo_De_Caso_Na_Região_Centro_Oeste
