# Guia de Configuração de IoT

Este documento descreve uma abordagem prática e segura para configurar ambientes de IoT, com foco em edge devices conectados a uma infraestrutura em nuvem. A arquitetura recomendada é Edge → Gateway (opcional) → Cloud, com comunicação baseada em MQTT sobre TLS mutual, provisionamento seguro de dispositivos e OTA (atualizações over-the-air).

## Objetivo
Fornecer um conjunto de padrões, passos e exemplos de configuração para facilitar a implantação, operação e evolução de soluções IoT robustas, seguras e observáveis.

## Escopo
- Dispositivos de borda (edge) com conectividade Wi-Fi, Ethernet ou celular.
- Gateways quando necessário para agregação de dados de múltiplos dispositivos.
- Backend em nuvem com: registro de dispositivos, twin/shadow, broker de mensagens, pipeline de dados e observabilidade.
- Provisionamento seguro de dispositivos (certificados, credenciais rotativas).
- OTA para atualização de firmware/software.
- Boas práticas de segurança, configuração de rede, monitoramento e logging.

> Observação: este guia é intencionalmente agnóstico em relação a provedores específicos. Adapta-se a brokers MQTT públicos/privados (Mosquitto, EMQX, HiveMQ) ou serviços em nuvem (ex.: AWS IoT, Azure IoT, GCP IoT Core).

## Arquitetura Recomendada
- Dispositivo Edge: agente mínimo que coleta métricas e envia mensagens para o broker MQTT. Mantém pouca superfície de ataque e facilita atualizações OTA.
- Gateway (opcional): agrega dados de vários edge devices, executa pré-processamento e enfileira mensagens para o Cloud.
- Cloud: serviço de gerenciamento de dispositivos (registro, twin/shadow), broker de mensagens, pipeline de dados e observabilidade.
- Comunicação: MQTT sobre TLS mutual (TLS mutual authentication) com certificados de cliente emitidos por uma CA confiável.

### Camadas de software
1) Edge
   - Agenete leve, coleta métricas de health, estado de sensores e logs básicos.
   - Publica para tópicos MQTT autorizados, com autorização baseada em device_id.
2) Gateway (opcional)
   - Agrega dados de edge devices, aplica filtros simples, garante roteamento para o Cloud.
3) Cloud
   - Serviços de registro de dispositivos (Device Registry), Twin/Shadow (estado desejado/relatório), broker MQTT, pipelines de dados e observabilidade.


## Princípios de Projeto
- Segurança por Design: gestão de segredos, rotação de credenciais e validação de entradas.
- Idempotência: reenvio de mensagens não deve corromper o estado.
- Observabilidade: logs, métricas, tracing para tráfego MQTT, falhas de OTA e conectividade.
- Portabilidade: design agnóstico a provedor para facilitar substituição ou multi-cloud.
- Escalabilidade: arquitetura baseada em eventos facilita escala horizontal.

## Provisionamento e Segurança
- Registro de dispositivos com um identificador único (device_id) e um certificado X.509 emitido por uma CA confiável.
- Provisionamento inicial: fardo de certificados, configuração de broker, tópicos permitidos e políticas de ACL.
- Rotação de credenciais: certificados com validade curta (por exemplo 1-3 anos) e mecanismos de revogação.
- Pinagem de CA e validação de hostname no cliente MQTT.
- Segredos armazenados apenas no hardware seguro ou no keystore do SO com acesso controlado.

## Transporte, Protocolos e Segurança
- MQTT sobre TLS (TLS 1.2+), porta típica 8883.
- TLS mutual (mTLS): certificado de cliente e CA raiz confiável pelo broker.
- ACLs para controlar publicação/implantação de assinaturas por dispositivo.
- Atualizações de firmware via OTA com assinatura de código verificada.
- Fluxo de rotação de certificados com confirmação de aplicação antes de desativar o antigo.

## OTA (Atualizações Over-The-Air)
- Assinar firmemente os artefatos de firmware (firmware binário, packages) com assinatura digital.
- Verificar integridade (hash SHA-256) antes de aplicar a atualização.
- Suporte a rollback em caso de falha na atualização.
- Mecanismo de download seguro (HTTPS/SFTP) com verificação de fingerprint/assinatura.

## Observabilidade
- Logs de conectividade, falhas de TLS, falhas de OTA e falhas de entrega de mensagens.
- Métricas: tempo de conexão, taxa de mensagens, tamanho de payload, jitter de entrega.
- Health checks periódicos no dispositivo (uptime, memória, CPU, disponibilidade do broker).
- Dashboards para visão do estado de edge/gateway/cloud.

## Configuração de Rede e Segurança de Rede
- Recomendar redes segmentadas: edge na rede IoT, gateway na DMZ, cloud na VPC.
- Regras de firewall limitando portas (ex.: 8883 MQTT, 443 OTA) a destinos autorizados.
- Uso de DNS com validação de TLS, bloqueio de tráfego não autorizado.
- HSTS/CT para domínios OTA se aplicável.

## Modelagem de Dados e Twin/Shadow
- Twin/Shadow: representa estado desejado (desired) e relatório (reported) para dispositivos.
- Eventos MQTT com payloads estruturados (JSON ou CBOR) com schema versionado.
- Definições de atributos como: status, firmware_version, battery_level, sensor_readings.

## Configuração de Dispositivos (Edge) e Gateway
- Edge: mínimo possível de software; coleta de métricas, telemetria e comandos.
- Gateway: proxy MQTT, agregação, roteamento, políticas de QoS.
- Configurações devem ser externas (externalized config) para facilitar rollouts sem reflashed.

## Gerenciamento de Credenciais
- Armazenamento seguro de chaves privadas; proteção por hardware quando possível.
- Rotação periódica e mecanismos de revogação.
- Segredos não devem estar codificados no firmware.

## Padrões de Configuração de Arquivos
- Use formatos legíveis (YAML/JSON) com validação de esquema.
- Não armazenar segredos em texto simples em repositórios.
- Versão de configuração associada à versão do firmware.

### Exemplo de configuração (Edge)
```yaml
# Exemplo: Edge device config (edge-001)
device:
  id: edge-001
  role: edge
  cert_paths:
    cert: /etc/iot/certs/edge-001.crt
    key: /etc/iot/certs/edge-001.key
    ca: /etc/iot/certs/ca.pem
mqtt:
  broker: mqtts://broker.example.com:8883
  client_id: edge-001
  topics:
    telemetry: "devices/edge-001/telemetry"
    commands: "devices/edge-001/commands"
  tls:
    verify_hostname: true
    require_tls: true
security:
  rotation_interval_days: 90
  ota_signature_verification: true
ota:
  server: https://ota.example.com/firmware
  hash_algorithm: SHA256
  signer: vendor
```

### Exemplo de configuração (Gateway)
```yaml
# Exemplo: Gateway config
gateway:
  id: gateway-01
  edge_proxy:
    enabled: true
    mqtt_broker: mqtts://broker.example.com:8883
  acl:
    - topic: devices/+/telemetry
      allow: publish,subscribe
    - topic: devices/+/commands
      allow: subscribe
cloud:
  provider: "custom-cloud"
  mqtt_bridge: mqtts://cloud-broker.example.com:8883
  pipeline:
    - name: ingest
      type: kinesis
      region: us-east-1
```

### Exemplo de configuração (Cloud)
```yaml
cloud:
  devices_registry: true
  tls_policy: strict
  metrics_enabled: true
  dashboards:
    - name: IoT Health
      panels: [uptime, mqtt_latency, ota_success]
```

## Guia de Validação e Testes
- Valide esquemas de configuração com linting simples.
- Teste de conectividade edge ↔ broker com certificados válidos.
- Teste de OTA com firmware de teste e rollback.
- Teste de rotação de credenciais e revogação.
- Verifique logs, métricas e dashboards simulando falhas de conectividade.

## Checklist de Implantação
- [ ] Arquivos de configuração validados por esquema.
- [ ] Certificados gerados e instalados no edge/gateway/cloud conforme papel.
- [ ] ACLs configuradas no broker MQTT.
- [ ] Política de rotação de credenciais definida.
- [ ] OTA configurado com assinatura e verificação.
- [ ] Observabilidade ativa (logs, métricas, dashboards).
- [ ] Firewall e rede segmentada.

## Glossário
- Edge: dispositivo de borda que coleta dados.
- Gateway: intermediário entre edge e cloud.
- MQTT: Protocolo de mensagens leve.
- TLS mutual (mTLS): autenticação mútua entre cliente e broker.
- OTA: Atualizações Over-The-Air.
- Twin/Shadow: representações do estado do dispositivo no cloud.

## Referências
- Práticas comuns de IoT em MQTT com TLS mutual.
- Documentação de brokers MQTT (Mosquitto, EMQX, HiveMQ).
- Boas práticas de Provisioning, OTA e Observabilidade em IoT.

