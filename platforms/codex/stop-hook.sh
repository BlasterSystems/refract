input=$(cat); case "$input" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0;; esac; cd "$PWD" && ( {{TEST_COMMAND}}
) >/dev/null 2>&1 && exit 0; printf '%s\n' '{"decision":"block","reason":"The configured test command failed. Run it, fix the failures, then finish."}'
