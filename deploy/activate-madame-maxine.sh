#!/bin/sh
set -eu
systemctl --user stop office-display-client.service
trap 'systemctl --user start office-display-client.service' EXIT
cd "$HOME/madame-maxime"
# Existing application and hardware options remain unchanged. No DMX by default.
/usr/bin/python3 madame_maxime.py "$@"
