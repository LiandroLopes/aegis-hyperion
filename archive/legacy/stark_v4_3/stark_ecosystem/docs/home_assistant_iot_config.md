# Configuração de IoT com Home Assistant

Este documento descreve uma abordagem orientada a componentes para conectar dispositivos IoT com Home Assistant (HA), explorando as principais integrações, arquitetura recomendada, passo a passo de implantação, exemplos de configuração e boas práticas de segurança. O objetivo é fornecer um guia prático, reutilizável e seguro para equipes de engenharia de software e operações.

## Abordagem e Arquitetura (thought)

Para IoT com Home Assistant, adotamos uma arquitetura modular e orientada a eventos, com o HA atuando como orquestrador central. Os dispositivos se conectam a um broker MQTT (ou por meio de integrações diretas quando disponíveis), e serviços como ESPHome, Zigbee2MQTT/ZHA e Z-Wave JS fornecem camadas específicas de conectividade. A comunicação entre componentes é baseada em mensagens assíncronas (MQTT, discovery) para facilitar substituição de dispositivos e escalabilidade.

Princípios adotados:
- Claridade: separação de responsabilidades entre broker MQTT, bridges/portas, e HA.
- Confiabilidade: uso de discovery, autenticação forte, e backups de configuração.
- Manutenibilidade: configuração via arquivos (secrets.yaml) e integrações UI; documentação centralizada.
- Performance: uso de tópicos MQTT organizados; limitação de mensagens de estado e retain adequado.

Arquitetura de alto nível:
- Home Assistant (núcleo de orquestração)
- Broker MQTT (p.ex., Mosquitto) com autenticação e TLS opcional
- Bridges/Integrações de dispositivos:
  - ESPHome (dispositivos ESP32/ESP8266)
  - Zigbee com Zigbee2MQTT ou ZHA (ou Z-Wave com Z-Wave JS)
- Fontes de dados adicionais (opcional): automatizações, scripts, Node-RED

Este modelo facilita substituição de hardware, upgrades de software e isolamento de falhas, mantendo o HA como fonte única de configuração e automação.

## Pré-requisitos

- Hardware recomendado: Raspberry Pi 4+ ou máquina com HA OS/HA Core em contêiner; rede estável com IP fixo/ reservado via DHCP.
- Home Assistant instalado (HA OS, Docker ou Supervised) com acesso UI.
- Acesso à rede para dispositivos IoT (mesmo segmento/ VLAN com rotas adequadas).
- Conhecimento básico de YAML e conceitos de MQTT, ESPHome, Zigbee/Z-Wave (quando usados).
- Certificados TLS para MQTT (opcional, recomendado para produção).

## Componentes-chave e integrações

- MQTT Broker: Mosquitto (ou EMQX/ZMQ) – broker central para dispositivos e automações.
- ESPHome: firmware para ESP32/ESP8266, fácil integração com HA via MQTT/Discovery.
- Zigbee2MQTT ou ZHA/Z-Wave JS: conectividade de dispositivos Zigbee/Z-Wave.
- Home Assistant Integrations: Discovery, Entities, Automations.
- Secrets file: secrets.yaml para armazenar senhas de forma segura.

## Passos de implantação (alto nível)

1) Planejar topologia de rede e dispositivos
- Liste dispositivos IoT, tipos de conectividade (MQTT, Zigbee, Z-Wave, Wi-Fi, BLE).
- Defina nomes descritivos para entidades (sensor.living_room_temp, switch.kitchen_lamp).

2) Instalar Home Assistant
- Escolha entre Home Assistant OS (recomendado para simplicidade), ou HA Core em Docker.
- Verifique requisitos de hardware e atualizações.

3) Instalar e configurar o MQTT Broker
- Opção A: Mosquitto Add-On (HA OS)
- Opção B: broker externo (EMQX, Mosquitto em docker)
- Configure autenticação e TLS se possível.

4) Configurar HA para usar MQTT
- Ativar a integração MQTT via UI (_config flow_) ou adicionar configuração em configuration.yaml.
- Habilitar Discovery (+ discovery_prefix se necessário).

5) Configurar dispositivos ESPHome
- Flash ESPHome com firmware adequado (sensor, relé, etc.).
- Adicionar integração ESPHome no HA para discovery automático.

6) Configurar Zigbee/Z-Wave (opcional)
- Zigbee: Zigbee2MQTT (recomendado para maior compatibilidade) ou ZHA.
- Z-Wave: Z-Wave JS (com dongle USB compatível).

7) Segurança
- Use secrets.yaml para senhas.
- Ative TLS para MQTT e suporte a autenticação forte.
- Separe a rede de IoT (segundo princípio de minimização de superfície de ataque).

8) Automação e automação segura
- Criar automações de exemplo via UI ou YAML (config idioma PT-BR).
- Testar com simulações antes de colocar em produção.

9) Backups e recuperação
- Use snapshots/backups do HA (incluindo configuração, automações, e estados).

## Configuração de exemplo (HA config.yaml e ESPHome)

Observação: para ESPHome, os arquivos de configuração residem no repositório ESPHome e são compilados para os dispositivos, que se conectam ao broker. Abaixo, exemplos de configuração no HA e no broker.

### 1) MQTT no Home Assistant (configuration.yaml)

```yaml
# configuration.yaml
mqtt:
  broker: 192.168.1.10  # endereço IP do broker MQTT
  port: 1883
  username: !secret mqtt_username
  password: !secret mqtt_password
  discovery: true
  discovery_prefix: homeassistant
  birth_message:
    topic: 'homeassistant/status'
    payload: 'online'
    retain: true
  will_message:
    topic: 'homeassistant/status'
    payload: 'offline'
    retain: true
```

### 2) Secrets (secrets.yaml)

```yaml
# secrets.yaml
mqtt_username: 'ha_mqtt_user'
mqtt_password: 'senha_morte_segura'
```

### 3) ESPHome (exemplo de device.yaml no ESPHome)

```yaml
esphome:
  name: living_room_motion
  platformio_options:
    reboot_timeout: 60s

esp32:
  board: nodemcu-32s

wifi:
  ssid: 'sua_rede'
  password: 'sua_senha_wifi'
  ap_lock: true

mqtt:
  broker: 192.168.1.10
  username: 'ha'
  password: 'senha_mqtt'
  discovery: true
  discovery_prefix: homeassistant

sensor:
  - platform: dht
    model: DHT22
    pin: 4
    temperature:
      name: 'Living Room Temperature'
    humidity:
      name: 'Living Room Humidity'
    update_interval: 60s
```

> Observação: substitua os valores de rede e credenciais pelos seus. ESPHome oferece integração automática via discovery com HA.

### 4) Automação de exemplo (configuration.yaml ou via UI)

```yaml
# Exemplo simples: acender a luz quando o sensor detectar movimento
alias: Acender Luz com Movimento
trigger:
  - platform: state
    entity_id: binary_sensor.living_room_motion
    to: 'on'
action:
  - service: homeassistant.turn_on
    entity_id: switch.living_room_lamp
```

ou via UI, crie uma automação com gatilho de estado do sensor de movimento.

## Segurança e boas práticas

- Utilize secrets.yaml para senhas e tokens.
- Habilite TLS/SSL para MQTT com credenciais fortes.
- Ative autenticação de usuário no HA e dedique um usuário específico para automação/máquina.
- Segmente a rede: IoT em VLAN diferente quando possível; bloquear acessos desnecessários.
- Faça backups regulares de configuração e automações.

## Testes e validação

- Verifique logs do MQTT para mensagens de conexão/disconexão.
- Use ferramentas de teste MQTT (mosquitto_pub/sub, MQTT Explorer).
- Valide que as entidades criadas no HA aparecem e atualizam com dados reais.
- Simule falhas de rede para confirmar que HA reidentifica e recupera.

## Recursos adicionais

- Documentação oficial do Home Assistant: https://www.home-assistant.io/
- ESPHome: https://esphome.io/
- Zigbee2MQTT: https://www.zigbee2mqtt.io/
- ZHA (Zigbee Home Automation): https://www.home-assistant.io/integrations/zigbee_home_assistant/
- Z-Wave JS: https://zwave-js.github.io/node-zwave-js/
- Secrets in Home Assistant: https://www.home-assistant.io/docs/configuration/secrets/

Este guia serve como referência inicial. Adapte conforme contratos de requisitos, políticas de segurança e especificidades do seu ambiente.
