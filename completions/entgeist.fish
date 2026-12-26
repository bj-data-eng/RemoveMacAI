# fish completion for entgeist. Put it in ~/.config/fish/completions.

# --keep takes comma-separated names, so each one keeps the names typed before it.
function __entgeist_features
    set -l before (string replace -ra -- '^--keep=|[^,]*$' '' (commandline -ct))
    printf '%s\n' $before(entgeist features 2>/dev/null | string replace -r -- '\s+' \t)
end

function __entgeist_tweaks
    entgeist tweaks --json 2>/dev/null | string replace -rf '.*"id" : "(.*)".*' '$1'
end

# Only these can go in an exported profile; the rest are per-user settings.
function __entgeist_profile_tweaks
    entgeist tweaks --json 2>/dev/null |
        awk '/"id" :/ { gsub(/[",]/, "", $3); id = $3 } /"profile" : true/ { print id }'
end

# Checks the subcommand itself, so `background off` doesn't count as `off`.
function __entgeist_using
    set -l words (commandline -opc)
    contains -- "$words[2]" $argv
end

set -l commands status off on features tweaks apply undo background clean maintenance export revert app
set -l top "not __fish_seen_subcommand_from $commands"

complete -c entgeist -f
complete -c entgeist -n $top -a status -d 'Show what is on and how much space the models take'
complete -c entgeist -n $top -a off -d 'Turn Apple Intelligence off'
complete -c entgeist -n $top -a on -d 'Turn Apple Intelligence back on, keep the other tweaks'
complete -c entgeist -n $top -a features -d 'List the feature names'
complete -c entgeist -n $top -a tweaks -d 'List every tweak and whether it is applied'
complete -c entgeist -n $top -a apply -d 'Apply tweaks'
complete -c entgeist -n $top -a undo -d 'Undo tweaks'
complete -c entgeist -n $top -a background -d "Other apps' background items"
complete -c entgeist -n $top -a clean -d 'Show space to get back, move some to the Trash'
complete -c entgeist -n $top -a maintenance -d 'What entgeist does by itself'
complete -c entgeist -n $top -a export -d 'Write the profile for an MDM'
complete -c entgeist -n $top -a revert -d 'Undo everything entgeist changed'
complete -c entgeist -n $top -a app -d 'Open the entgeist app'

complete -c entgeist -n '__entgeist_using off export' -l keep -x \
    -a '(__entgeist_features)' -d 'Leave these features on'
complete -c entgeist -n '__entgeist_using apply export' -l preset -x \
    -a 'recommended privacy' -d 'Apply a preset, Apple Intelligence off included'
complete -c entgeist -n '__entgeist_using off apply undo clean' -l dry-run \
    -d 'Show what would change, change nothing'
complete -c entgeist -n '__entgeist_using off apply undo background clean' -l yes -d 'Do not ask'
complete -c entgeist -n '__entgeist_using features tweaks' -l json -d 'Print JSON for scripts'
complete -c entgeist -n '__entgeist_using export' -l no-ai -d 'Leave Apple Intelligence out'
complete -c entgeist -n '__entgeist_using apply undo' -a '(__entgeist_tweaks)'
complete -c entgeist -n '__entgeist_using export' -a '(__entgeist_profile_tweaks)'
complete -c entgeist -n '__entgeist_using export' -F
complete -c entgeist -n '__entgeist_using clean' \
    -a 'aerials installers ios-firmware derived-data device-support simulators caches snapshots'
complete -c entgeist -n '__entgeist_using background; and test (count (commandline -opc)) -eq 2' -a 'off on'
complete -c entgeist -n '__entgeist_using maintenance; and test (count (commandline -opc)) -eq 2' -a 'status watch clean'
complete -c entgeist -n '__entgeist_using maintenance; and test (count (commandline -opc)) -eq 3' -a 'on off'
complete -c entgeist -n '__entgeist_using maintenance; and test (count (commandline -opc)) -gt 3' \
    -a 'installers ios-firmware derived-data device-support'
