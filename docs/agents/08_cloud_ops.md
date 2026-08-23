# Agent Specification: CloudOpsEngineer

## 1. Identification
- **Canonical Name:** `CloudOpsEngineer`
- **Legacy Alias:** `DevOpsAgent`
- **Python Module:** `agents.cloud_ops.CloudOpsEngineer`

## 2. Objective
Automates infrastructure as code (IaC), Docker containerization, and CI/CD pipelines.

## 3. Primary Responsibilities
- Generates multi-stage Dockerfiles and docker-compose.yml configurations.
- Creates GitHub Actions CI/CD workflows (.github/workflows/).
- Configures systemd service unit files for Linux hosts.

## 4. Inputs and Outputs
- **Inputs:** Infrastructure requirements and project technology stack.
- **Outputs:** Infrastructure manifests (Dockerfile, docker-compose.yml, CI workflows).

## 5. Tool Registry
- Registered tools: `write_file`, `run_command`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Executes on-demand after software components are verified.

## 9. Validation & Testing
Validated by YAML and Dockerfile syntax validation.

## 10. Known Limitations
Running containers requires an active Docker daemon on the host.
