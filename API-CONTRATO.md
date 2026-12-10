# SANITapp Radar — contrato da API

O painel consulta **um único endereço** (`GET`) a cada 5 segundos e espera um JSON no formato abaixo.
Quem tem o sistema de OS e o rastreamento GPS só precisa expor esse endpoint. Ele pode ser uma rota nova
no backend que já existe, que junta os dados das duas fontes.

## Como ligar

No arquivo `sanitapp-radar.html`, no bloco **CONFIGURAÇÃO**:

```js
api: 'https://api.suaempresa.com.br/radar',
token: 'xxxx',        // opcional: vai como  Authorization: Bearer xxxx
intervaloSeg: 5,
```

Ou, sem editar o arquivo: `sanitapp-radar.html?api=https://api.suaempresa.com.br/radar`

Sem `api` configurada, o painel roda a simulação de demonstração.

### Requisitos do servidor
- **HTTPS** e **CORS liberado** para o endereço de onde a TV abre o painel
  (`Access-Control-Allow-Origin`; se usar token, liberar também o cabeçalho `Authorization`).
  Se o painel for aberto direto do arquivo (`file://`), a origem chega como `null`. O ideal é hospedar o
  `sanitapp-radar.html` no mesmo servidor da API, e aí o CORS nem é necessário.
- Responder em menos de 10 s. Se a API cair, o painel mantém os últimos dados e mostra
  "Sem conexão com a API · última atualização HH:MM".
- Se houver token, use um token **somente leitura**: ele fica salvo no arquivo HTML.

## Formato da resposta

```json
{
  "tecnicos": [
    {
      "id": "17",
      "nome": "Rafael Souza",
      "sigla": "RS",
      "funcao": "Técnico aplicador",
      "veiculo": "Fiat Strada · QZX-4E21",
      "cor": "#c2552a",
      "lat": -3.1040, "lng": -60.0128,
      "status": "no_local",
      "os": "OS-2481",
      "eta_min": null,
      "rastro": [[-3.0955, -60.0195], [-3.0990, -60.0170]]
    }
  ],
  "ordens": [
    {
      "id": "OS-2481",
      "cliente": "Clínica Vida",
      "servico": "Desinsetização — baratas e formigas",
      "endereco": "R. Pará, 410 · Adrianópolis",
      "lat": -3.1040, "lng": -60.0128,
      "tipo": "desinsetizacao",
      "ordem_roteiro": 2,
      "status": "em_execucao",
      "progresso": 68,
      "fotos": 3, "fotos_total": 4,
      "etapas": ["Inspeção", "Aplicação de gel", "Pulverização", "Certificado"],
      "fotos_urls": ["https://seu-servidor/fotos/OS-2481/1.jpg", "https://seu-servidor/fotos/OS-2481/2.jpg"],
      "tecnico": "17",
      "sla": "2026-12-10T12:35:00-04:00",
      "previsao_termino": "2026-12-10T11:08:00-04:00",
      "eventos": {
        "aberta": "2026-12-10T09:02:00-04:00",
        "despachado": "2026-12-10T09:24:00-04:00",
        "deslocamento": "2026-12-10T09:24:00-04:00",
        "no_local": "2026-12-10T10:08:00-04:00",
        "concluido": null
      }
    }
  ],
  "resumo": { "os_hoje": 24, "concluidas": 16, "no_prazo": 15 },
  "eventos": [
    { "id": "ev-9912", "hora": "2026-12-10T10:59:00-04:00", "tipo": "alerta",
      "texto": "Thiago Freitas: trânsito lento na Av. Coronel Teixeira" }
  ]
}
```

### Técnicos (`tecnicos`)
| Campo | Obrigatório | Descrição |
|---|---|---|
| `id` | sim | Identificador único (texto ou número). |
| `nome` | sim | Nome exibido. |
| `lat`, `lng` | sim | Última posição GPS (graus decimais). |
| `status` | sim | `disponivel`, `em_rota` ou `no_local`. |
| `os` | quando em rota/no local | `id` da OS em que o técnico está **agora**. As demais OS do dia dele vêm em `ordens`, com `tecnico` igual ao `id` dele. |
| `sigla` | não | Letras do marcador. Padrão: iniciais do nome. |
| `funcao`, `veiculo` | não | Aparecem no painel de destaque. |
| `cor` | não | Cor do técnico. Padrão: paleta automática. |
| `eta_min` | não | Minutos até chegar. Se ausente, o painel estima pela rota nas ruas. |
| `rastro` | não | Lista `[lat, lng]` do caminho já percorrido até esta OS. Se ausente, o painel monta o rastro com as posições recebidas desde que abriu. |

### Ordens de serviço (`ordens`)
Envie as OS **do dia**: agendadas, abertas, em andamento e concluídas. Cada técnico pode ter várias OS: o painel monta o **roteiro do dia** de cada um com as OS em que `tecnico` é o `id` dele, na ordem de `ordem_roteiro`. O painel mostra até 8 nos cards,
priorizando atrasadas e em execução. Uma OS que some da lista sai do painel.

| Campo | Obrigatório | Descrição |
|---|---|---|
| `id` | sim | Ex.: `OS-2481`. |
| `cliente` | sim | Nome do cliente. |
| `lat`, `lng` | sim | Local do atendimento. OS sem coordenada válida é ignorada. |
| `status` | sim | `agendada` (no roteiro de um técnico, ainda não iniciada), `aguardando` (sem técnico), `em_rota`, `em_execucao`, `atrasada` ou `concluida`. |
| `tecnico` | não | `id` do técnico atribuído. |
| `ordem_roteiro` | não | Posição da OS no roteiro do dia do técnico (1, 2, 3…). |
| `servico`, `endereco` | não | Textos do card e do destaque. |
| `tipo` | não | `desinsetizacao`, `desratizacao`, `descupinizacao`, `sanitizacao`, `nebulizacao` ou `aves` (define ícone, cor, etapas e foto ilustrativa). Padrão `desinsetizacao`. |
| `progresso` | não | 0–100. |
| `fotos`, `fotos_total` | não | Fotos enviadas / esperadas. Padrão de `fotos_total`: 4. |
| `fotos_urls` | não | Endereços (https) das fotos que o técnico tirou no serviço. Elas substituem as fotos ilustrativas nos cards e no destaque, que passa a exibi-las em sequência. As imagens precisam abrir na TV sem login. |
| `etapas` | não | Nomes das etapas. A etapa atual é calculada pelo progresso. |
| `sla` | recomendado | Prazo (ISO 8601 com fuso, ex. `-04:00` para Manaus). |
| `previsao_termino` | não | Exibido como "Término previsto". |
| `eventos` | não | Horários de `aberta`, `despachado`, `deslocamento`, `no_local`, `concluido` (linha do tempo). |

### `resumo` (opcional)
Números do topo. Se ausente, o painel calcula: **concluídas** e **SLA no prazo** a partir das OS
`concluida` enviadas (concluída até o `sla`), e **OS hoje** = concluídas + ativas.

### `eventos` (opcional)
Mensagens da faixa **AO VIVO**. `tipo`: `info`, `sucesso`, `alerta`, `erro` ou `foto` (muda a cor).
Mande os eventos mais recentes, por exemplo os últimos 20, com `id` estável: o painel não repete
um evento que já mostrou. Mesmo sem esta lista, o painel gera eventos sozinho quando uma OS muda
de status (técnico a caminho, chegou, concluída, passou do SLA).

## Testar sem a API pronta

O arquivo `api-exemplo.py` simula esse endpoint com técnicos em movimento:

```
python api-exemplo.py
```

Depois abra `http://localhost:8765/sanitapp-radar.html?api=http://localhost:8766/radar`
(com o painel servido por `python -m http.server 8765` na mesma pasta).
