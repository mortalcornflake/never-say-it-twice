# never-say-it-twice demo: replays real recorded Claude Code runs (demo/runs/shots.json) with captions.
# Build: vhs demo/demo.tape   (from the repo root; writes demo/out/demo.mp4)
Output demo/out/demo.mp4

Set Shell "bash"
Set FontSize 25
Set Width 1920
Set Height 1080
Set Padding 36
Set Theme "Catppuccin Mocha"
Set TypingSpeed 0ms
Set WaitTimeout 90s

Hide
Type "exec env -i PATH='__PATH__' HOME=/tmp TERM=xterm-256color LANG=en_US.UTF-8 bash --noprofile --norc"
Enter
Sleep 500ms
Type "export PS1='$ ' PROMPT_COMMAND= && clear"
Enter
Sleep 500ms
Hide
Type "clear; python3 demo/show.py title"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3s
Hide
Type "clear; python3 demo/show.py 1"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 2"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 3"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 4"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 5"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 6"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 7"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 8"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py 9"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 3.5s
Hide
Type "clear; python3 demo/show.py end"
Enter
Sleep 300ms
Show
Wait+Screen /· · ·/
Sleep 5s
