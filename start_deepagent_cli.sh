#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${BASE_DIR}/.env"

log_info()  { printf "\033[1;34m[INFO]\033[0m %s\n" "$*"; }
log_warn()  { printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
log_error() { printf "\033[1;31m[ERROR]\033[0m %s\n" "$*"; }

# 安全加载 .env：去掉包裹符（引号/反引号），忽略注释与空行
load_env_safely() {
  if [[ ! -f "$ENV_FILE" ]]; then
    log_warn ".env 文件未找到：$ENV_FILE"
    return 0
  fi

  log_info "加载 .env 环境变量：$ENV_FILE"
  while IFS= read -r raw_line || [[ -n "$raw_line" ]]; do
    # 去前后空白
    line="${raw_line#"${raw_line%%[![:space:]]*}"}"
    line="${line%"${line##*[![:space:]]}"}"
    # 跳过空行与注释
    [[ -z "$line" || "${line:0:1}" == "#" ]] && continue

    # 支持 "export KEY=VAL" 或 "KEY=VAL"
    if [[ "$line" =~ ^export[[:space:]]+([A-Za-z_][A-Za-z0-9_]*)=(.*)$ ]]; then
      key="${BASH_REMATCH[1]}"
      val="${BASH_REMATCH[2]}"
    elif [[ "$line" =~ ^([A-Za-z_][A-Za-z0-9_]*)=(.*)$ ]]; then
      key="${BASH_REMATCH[1]}"
      val="${BASH_REMATCH[2]}"
    else
      continue
    fi

    # 去前后空白
    val="${val#"${val%%[![:space:]]*}"}"
    val="${val%"${val##*[![:space:]]}"}"

    # 去掉首尾配对的引号或反引号
    if [[ "$val" =~ ^\"(.*)\"$ ]]; then
      val="${BASH_REMATCH[1]}"
    elif [[ "$val" =~ ^\'(.*)\'$ ]]; then
      val="${BASH_REMATCH[1]}"
    elif [[ "$val" =~ ^\`(.*)\`$ ]]; then
      val="${BASH_REMATCH[1]}"
    fi

    # 去掉值内的裸反引号（防止意外命令替换）
    val="${val//\`/}"

    export "$key=$val"
  done < "$ENV_FILE"
}

normalize_openai_base_url() {
  if [[ -n "${OPENAI_BASE_URL:-}" ]]; then
    local u="$OPENAI_BASE_URL"

    # 去掉尾部的 /chat/completions（若存在）
    if [[ "$u" =~ /v1/chat/completions/?$ ]]; then
      u="${u%/chat/completions*}"
    elif [[ "$u" =~ /chat/completions/?$ ]]; then
      u="${u%/chat/completions*}"
      # 标准化为以 /v1 结尾
      if [[ ! "$u" =~ /v1/?$ ]]; then
        u="${u%/}/v1"
      fi
    fi

    # 若不是以 /v1 结尾，则补上
    if [[ ! "$u" =~ /v1/?$ ]]; then
      u="${u%/}/v1"
    fi

    if [[ "$u" != "$OPENAI_BASE_URL" ]]; then
      log_warn "检测到 OPENAI_BASE_URL 包含具体接口路径，已自动修正为 Base URL：$u"
    else
      log_info "使用 OPENAI_BASE_URL：$u"
    fi
    export OPENAI_BASE_URL="$u"
  fi
}

normalize_model_name_if_needed() {
  # 如果走 OpenAI 兼容通道（OPENAI_* 存在，且没有 ANTHROPIC_API_KEY）
  # 但 MODEL_NAME 是 Claude 系列，则自动改为 deepseek-reasoner（可通过 KEEP_MODEL=1 跳过）
  if [[ -n "${OPENAI_API_KEY:-}" && -n "${OPENAI_BASE_URL:-}" && -z "${ANTHROPIC_API_KEY:-}" ]]; then
    if [[ "${MODEL_NAME:-}" =~ ^[Cc]laude ]]; then
      if [[ "${KEEP_MODEL:-0}" != "1" ]]; then
        log_warn "检测到使用 OpenAI 兼容通道但 MODEL_NAME 为 Claude 系列，已自动切换为 deepseek-reasoner（设置 KEEP_MODEL=1 可保持原值）"
        export MODEL_NAME="deepseek-reasoner"
      else
        log_warn "KEEP_MODEL=1 已设置，保留 MODEL_NAME=${MODEL_NAME}"
      fi
    fi
  fi
}

ensure_cli_entrypoint_and_run() {
  local entry_deepagent="${BASE_DIR}/deepagent"
  local entry_py="${BASE_DIR}/enhanced_deepagent_cli.py"

  if [[ -f "$entry_deepagent" ]]; then
    if [[ ! -x "$entry_deepagent" ]]; then
      chmod +x "$entry_deepagent"
    fi
    log_info "启动 DeepAgent CLI：$entry_deepagent"
    exec "$entry_deepagent"
  elif [[ -f "$entry_py" ]]; then
    log_info "未找到可执行的 deepagent 脚本，回退至 python 启动：$entry_py"
    exec python3 "$entry_py"
  else
    log_error "未找到 CLI 入口（deepagent 或 enhanced_deepagent_cli.py）。请确认当前目录为项目根目录：$BASE_DIR"
    exit 1
  fi
}

main() {
  load_env_safely
  normalize_openai_base_url
  normalize_model_name_if_needed

  # 关键变量展示
  if [[ -n "${ANTHROPIC_API_KEY:-}" ]]; then
    log_info "检测到 Anthropic 配置，将优先使用 Claude 通道"
  elif [[ -n "${OPENAI_API_KEY:-}" && -n "${OPENAI_BASE_URL:-}" ]]; then
    log_info "检测到 OpenAI 兼容配置（DeepSeek/Ollama/Azure/OpenAI 等）"
  else
    log_warn "未检测到可用的 API 环境变量，请检查 .env"
  fi

  if [[ -n "${MODEL_NAME:-}" ]]; then
    log_info "当前模型：MODEL_NAME=${MODEL_NAME}"
  fi

  ensure_cli_entrypoint_and_run
}

main "$@"