#!/bin/bash
# known_hosts is hashed by default (HashKnownHosts yes), so hostnames cannot be
# recovered from it. Collect candidates from:
#   1. Host entries in the ssh config and its includes
#   2. ~/.ssh/hosts -- a plaintext list, appended to whenever you connect
#   3. any plaintext (non-hashed) lines still present in known_hosts
# In fuzzel's dmenu mode you can also type a host that is not in the list.
HOSTS=~/.ssh/hosts
touch "$HOSTS" 2>/dev/null

known_hosts=$(
    {
        grep -rhiE '^[[:space:]]*Host[[:space:]]+' \
            ~/.ssh/config ~/.ssh/config.d/* ~/.ssh/*.conf 2>/dev/null \
            | sed -E 's/^[[:space:]]*Host[[:space:]]+//I' \
            | tr -s '[:blank:]' '\n' | grep -viE '[*?!]'

        cat "$HOSTS" 2>/dev/null

        awk '!/^\|1\|/ && NF {print $1}' ~/.ssh/known_hosts 2>/dev/null | tr ',' '\n'
    } \
        | sed -e 's/^\[\(.*\)\]:[0-9]*$/\1/' -e 's/^\[//' -e 's/\]$//' \
        | grep -vE '^[[:space:]]*$'
)
selected=$(echo -e "$known_hosts" | sort -u | grep -v "^$" | fuzzel -d -p ' ')
[ -n "$selected" ] || exit 0
grep -qxF "$selected" "$HOSTS" 2>/dev/null || echo "$selected" >> "$HOSTS"
alacritty -e ssh "$selected"
