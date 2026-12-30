# Bash Overview

## TL;DR

Bash scripting is the glue language of Linux operations. It is used for deployment hooks, health checks, log cleanup, incident triage, file processing, and small automation tasks that do not justify a larger program. For an SRE, the goal is not just to make a script work once; it is to make failure visible, inputs safe, output predictable, and behavior repeatable.

See also: [Scripting FAQ](#interview-questions_1), [HackerRank Bash practice](#hackerrank), [Linux admin basics](basics.md), and [Linux troubleshooting](../../sre/troubleshooting/linux.md).

```mermaid
flowchart TD
    A[Input: args/files/stdin] --> B[Bash script]
    B --> C[Validation]
    C --> D[Command execution]
    D --> E[Logs and stdout]
    D --> F[Exit code]
    F --> G[CI, cron, systemd, or operator]
```

## Simple script to git checkout

This script demonstrates a common automation pattern: accept arguments, derive a local directory name, clone a repository if needed, check out a branch, and count files. In production scripts, always quote variables, validate arguments, and fail clearly when a command cannot continue.

```bash
# Clone a Git project if missing, check out a branch, and count files.
#!/usr/bin/env bash
set -euo pipefail

project="${1:?Usage: $0 <git-url> <branch>}"
branch="${2:?Usage: $0 <git-url> <branch>}"
base_dir="/home/bob/git"
project_dir="$(basename "${project}" .git)"

clone_project() {
  if [[ ! -d "${base_dir}/${project_dir}" ]]; then
    cd "${base_dir}"
    git clone "${project}"
  fi
}

git_checkout() {
  cd "${base_dir}/${project_dir}"
  git checkout "${branch}"
}

find_files() {
  find . -type f | wc -l
}

clone_project
git_checkout
find_files
```

## redirecting streams

A file descriptor is a unique identifier that the operating system assigns to an open file, pipe, socket, or terminal stream. Shell scripts commonly work with three standard descriptors:

- `0`: stdin, standard input.
- `1`: stdout, standard output.
- `2`: stderr, standard error.

Redirection controls where output and errors go. This matters for cron jobs, CI pipelines, and incident scripts because logs need to capture both normal output and failures.

Common redirection forms:

- `>` redirects stdout to a file.
- `2>` redirects stderr to a file.
- `2>&1` redirects stderr to wherever stdout currently points.
- `&>` redirects both stdout and stderr in Bash.

Example:

```bash
# Send stdout to file1.txt and then send stderr to the same destination as stdout.
ls -z > file1.txt 2>&1
```

Order matters. `ls -z 2>&1 > file1.txt` first points stderr at the current stdout, usually the terminal, and only then redirects stdout to the file. The common script pattern is:

```bash
# Discard both normal output and error output.
ls -z > /dev/null 2>&1
```

### single line modifications

You can open a custom file descriptor with `exec`, read from it, write to it, and then close it. This is useful when a script needs controlled read/write access to a file without reopening it repeatedly.

```bash
# Open a file as descriptor 3, read four characters, insert a dot, and close the descriptor.
echo "Suni lkumar@gmail.com" > email_file.txt
cat email_file.txt
# Suni lkumar@gmail.com -> observe there is a missing 4th letter.

exec 3<> email_file.txt
read -r -n 4 <&3
echo -n "." >&3
exec 3>&-

cat email_file.txt
# Suni.lkumar@gmail.com -> you can now see it is updated.
```

### multiline modifications

Here documents, or heredocs, let you provide multiple lines of input to a command. They are often used for remote SSH execution, config generation, and test fixtures.

```bash
# Run multiple commands on a remote server through SSH using a heredoc.
ssh root@server1 <<'EOF'
mkdir -p ~/heredocs
echo "heredocs" > ~/heredocs/heredocs.txt
EOF
```

Quote the heredoc delimiter, as in `<<'EOF'`, when you do not want the local shell to expand variables before sending the content.

## pipes

Pipes connect the stdout of one command to the stdin of another. They are the foundation of Unix text processing and are heavily used in operational one-liners.

### named-style redirection

This example sends a file into `sort` and writes the sorted result to another file.

```bash
# Sort abc.txt and write the sorted output to sorted_text.txt.
sort < abc.txt > sorted_text.txt
```

### anonymous pipes

Anonymous pipes pass output from one process directly to another process.

```bash
# Search for lines containing "o" and sort the matching output.
grep -i "o" filename.txt | sort
```

Avoid unnecessary `cat` when a command can read a file directly, but do not be dogmatic; readability matters.

One problem with pipelines is that failures in earlier commands may be hidden by later successful commands.

```bash
# Demonstrate that a later command can still run even when the earlier command fails.
ls -z | echo "hello"
```

In another example, the pipeline may fail at `sort`, but the final command can still make the overall result look successful.

```bash
# Without pipefail, the pipeline status can hide earlier command failures.
sort somefile.xtxt | uniq && echo "hello"
echo "$?"
```

### pipefail

`set -o pipefail` makes a pipeline fail if any command in the pipeline fails. This is important in scripts that run under CI, cron, deployment automation, or incident tooling.

```bash
# Enable pipefail so pipeline failures are visible.
set -o pipefail
sort somefile.xtxt | uniq && echo "hello"
echo "$?"
```

Use explicit exit codes when a pipeline failure should terminate the script.

```bash
# set-fail.sh: exit with a known code when a pipeline fails.
#!/usr/bin/env bash
set -o pipefail

sort newfile.txt | uniq || exit 80
```

```bash
# Run the script and inspect the custom exit code.
./set-fail.sh
echo "$?"
```

`noclobber` prevents accidental overwrite with `>`.

```bash
# noclobber.sh: prevent accidental file overwrite.
#!/usr/bin/env bash
set -o noclobber

echo "line1" > file1.txt
echo "line2" > file1.txt

sort somefile.txt | uniq || exit 100
```

`eval` executes a string as shell code. Use it rarely because it can turn data into executable code and create command injection risk.

```bash
# eval.sh: demonstrate eval, but avoid this pattern with untrusted input.
#!/usr/bin/env bash
cmd="ls -l"
eval "$cmd"
```

## arrays

Bash arrays store ordered values. Associative arrays store key-value pairs and require Bash 4 or newer. Arrays are useful for server lists, command arguments, filenames, and lookup maps.

```bash
# Demonstrate indexed arrays, array slicing, sorting, and associative arrays.
#!/usr/bin/env bash

declare -a servers
servers=("server1" "coding" "structure tests")

new_servers=("${servers[@]:0:1}" "server1.5" "${servers[@]:1}")
echo "${new_servers[@]}"

unset 'servers[1]'
echo "${servers[@]}"

declare -a array=("One" "Two" "Three")
array+=("Four" "Five" "Six")
echo "${array[@]}"

declare -a numbers=(5 1 3 2 4)
printf "%s\n" "${numbers[@]}" | sort -n

declare -A fruits
fruits=([apple]="red" [banana]="yellow" [cherry]="red")
echo "${fruits[apple]}"

fruits["green"]="pear"
echo "${fruits[green]}"

fruits["apple"]="new apple"
echo "${fruits[@]}"

unset 'fruits[banana]'
echo "${fruits[@]}"

for key in "${!fruits[@]}"; do
  echo "$key: ${fruits[$key]}"
done
```

Always quote `"${array[@]}"` when passing array values to commands. This preserves spaces inside values.

## variable expansion

Parameter expansion lets you provide defaults, assign defaults, slice strings, replace substrings, and inspect lengths without spawning external commands.

```bash
# Demonstrate default values, assignment, substring extraction, replacement, and string length.
#!/usr/bin/env bash

echo "Hello ${name1:-unknown}"

name="John Doe"
echo "Hello ${name:=unknown}"

echo "Hello, ${name:0:4}"

path="/Users/example/Downloads/file.txt"
echo "${path/Downloads/Documents}"

echo "Length: ${#path}"
```

`${var:-default}` uses a default without changing the variable. `${var:=default}` assigns the default if the variable is unset or empty.

## parameter expansion

`#` removes matching prefixes, and `%` removes matching suffixes. Double forms such as `##` and `%%` remove the longest match.

```bash
# Extract filenames and remove extensions with Bash parameter expansion.
#!/usr/bin/env bash

path="/home/user/Downloads"
echo "Path: ${path##*/}"

greeting="Hello World"
echo "${greeting#H}"
# ello World

echo "${greeting%d}"
# Hello Worl

my_text_file="/home/my_username/text_file.txt"
my_python_file="/usr/bin/app.py"

echo "${my_text_file##*/}"
echo "${my_python_file##*/}"
echo "${my_python_file%.*}"
```

Parameter expansion is faster and safer than shelling out to `basename`, `dirname`, `cut`, or `sed` for simple string operations.

## examples

Examples are where Bash habits become operational muscle memory. The scripts below intentionally show validation, logging, file handling, and exit behavior because those are the patterns that prevent automation from silently doing the wrong thing.

## bash unit testing

This script is a small file-processing example with helper functions. It validates arguments, checks file type, reads uncommented lines, rotates a log file, and logs output.

```bash
# Validate one filename argument, read uncommented lines, trim a log, and append output to app.log.
#!/usr/bin/env bash
set -euo pipefail

help() {
  local scriptname
  scriptname="$(basename "$0")"
  echo "Syntax: ${scriptname} <filename>"
  exit 1
}

validateOnlyOneArgument() {
  if [[ "$#" -ne 1 ]]; then
    echo "FAILED: exactly one argument is required" >&2
    return 1
  fi

  echo "PASSED: one argument passed"
  return 0
}

validateFileOnly() {
  local filename="$1"

  if [[ -f "${filename}" ]]; then
    echo "PASSED: file only"
    return 0
  fi

  if [[ -d "${filename}" ]]; then
    echo "FAILED: directory provided" >&2
    return 1
  fi

  echo "FAILED: file does not exist" >&2
  return 1
}

readUnCommentLinesInFile() {
  local filename="$1"

  while IFS= read -r line; do
    [[ "${line}" = \#* ]] && continue
    printf "%s\n" "${line}"
  done < "${filename}"
}

cleanLogFiles() {
  local logfile="$1"
  local default_lines=50

  [[ -f "${logfile}" ]] || touch "${logfile}"
  tail -n "${default_lines}" "${logfile}" > "${logfile}.tmp"
  mv "${logfile}.tmp" "${logfile}"
  echo "Info: housekeeping on ${logfile} completed"

  return 0
}

countNumberOfLinesInFile() {
  local count=0
  local filename="$1"

  while IFS= read -r _line; do
    ((count++))
  done < "${filename}"

  echo "${count}"
}

whoExecutesThisScript() {
  if [[ "${UID}" -ge 500 ]]; then
    echo "Info: non-root users can execute this script"
  fi
}

main() {
  local filename="$1"
  local logfilename="./app.log"
  local linecountinfile

  whoExecutesThisScript
  linecountinfile="$(countNumberOfLinesInFile "${filename}")"
  echo "lines in file: ${linecountinfile}"

  validateOnlyOneArgument "$@"
  validateFileOnly "${filename}"
  cleanLogFiles "${logfilename}"
  readUnCommentLinesInFile "${filename}"
}

[[ "$#" -ne 1 ]] && help
main "$1" | tee -a app.log
```

## Good practices

Good Bash scripts fail loudly, validate inputs, quote variables, avoid unsafe temp files, and return meaningful exit codes. They should be readable enough for a tired operator to understand during an incident.

### Bash reserved exit codes

```text
# Common shell exit codes.
0    success
1    general error
2    misuse of shell builtins
126  cannot execute
127  command not found
128  invalid exit argument or fatal signal base
130  script terminated by Ctrl-C
```

Useful strict-mode options:

- `set -e`: exits on unhandled command error.
- `set -u`: exits when an unset variable is used.
- `set -o pipefail`: catches errors in piped commands.

### set -e

Incorrect Bash script:

```bash
# safe.sh: without set -e, a failed command can be followed by a misleading success.
#!/usr/bin/env bash

ehco "hello"
exit 0
```

Correct Bash script:

```bash
# safe.sh: set -e exits when ehco fails.
#!/usr/bin/env bash
set -e

ehco "hello"
exit 0
```

### set -u

Incorrect Bash script:

```bash
# safe1.sh: unset last_name expands to an empty value by default.
#!/usr/bin/env bash

name="Sunil"
# last_name="Kumar"

echo "My full name is ${name} ${last_name}..!!"
exit 0
```

Corrected Bash version:

```bash
# safe1.sh: set -u fails when last_name is unset.
#!/usr/bin/env bash
set -u

name="Sunil"
echo "My full name is ${name} ${last_name}..!!"
exit 0
```

### set -o pipefail

Without `pipefail`, an earlier failure can be hidden by a later command in the pipeline.

```bash
# pipefail.sh: pipeline failure can be hidden without pipefail.
#!/usr/bin/env bash

cat non-existent-file.txt | sort | uniq
exit 0
```

The `echo` should not run if `cat` fails, but it can without `pipefail`.

```bash
# pipefail.sh: this echo can run even though cat fails.
#!/usr/bin/env bash

cat non-existent-file.txt | sort | uniq && echo "this line should not be executed"
exit 0
```

Use strict mode and an explicit termination function for clearer failure behavior.

```bash
# pipefail.sh: fail safely when a pipeline command fails.
#!/usr/bin/env bash
set -euo pipefail

readonly PIPE_ERROR=156

terminate() {
  local -r msg="${1}"
  local -r code="${2:-160}"
  echo "${msg}" >&2
  exit "${code}"
}

cat non-existent-file.txt | sort | uniq || {
  terminate "error in piped command" "${PIPE_ERROR}"
}

exit 0
```

## no-op command

The no-op command `:` is a shell builtin that intentionally does nothing and returns success. It is useful as a placeholder in branches, loops, or parameter expansion.

```bash
# Use : as a placeholder for a branch that intentionally does nothing.
#!/usr/bin/env bash

if [[ "${1:-}" = "start" ]]; then
  :
else
  echo "invalid string"
fi
```

## logging

Scripts should log useful events with timestamps. This is especially important when a script runs from cron, CI, or `systemd`.

```bash
# Define a simple UTC timestamped logger.
#!/usr/bin/env bash

log() {
  echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ")" "$@"
}

log "hello world"
```

## awk

`awk` is a domain-specific language for streaming text operations. It expects input from stdin, pipes, or files, splits records into fields, and runs actions against those records. Single quotes around awk programs prevent the shell from expanding awk variables such as `$1`.

```bash
# Print the first colon-separated field from /etc/passwd using awk.
awk -F ":" '{print $1}' /etc/passwd
awk -F ":" '{print $1}' < /etc/passwd
awk -F ":" '{print $1}' /etc/passwd
```

### built-in variables

- `NR`: total number of records, usually lines, processed so far across all input files.
- `NF`: number of fields in the current record.
- `FILENAME`: current file being processed.

Program block: `BEGIN`

Action block: `{print $1}`

```bash
# Print line number and full line for each record.
cat > file1.txt <<'EOF'
apple
banana
cherry
EOF

awk '{ print NR, $0 }' file1.txt
```

```bash
# Print field count and full line for each record.
cat > file2.txt <<'EOF'
apple banana cherry
grape mango
EOF

awk '{ print NF, $0 }' file2.txt
```

```bash
# Show how FILENAME and NR behave across multiple files.
cat > file1.txt <<'EOF'
apple
banana
EOF

cat > file2.txt <<'EOF'
grape
mango
EOF

awk '{ print FILENAME, NR, $0 }' file1.txt file2.txt
```

```bash
# Print filename, record number, field count, and line content.
awk '{ print "File:", FILENAME, "Record:", NR, "Fields:", NF, "Line:", $0 }' file1.txt file2.txt
```

### Field separator

Use `-F` to set the field separator.

```bash
# Print username and shell from /etc/passwd.
awk -F ":" '{print $1, $7}' /etc/passwd
```

Use `-v` to define an awk variable before executing the program.

```bash
# Pass shell variables into awk with -v.
awk -v var="Hello world" 'BEGIN { print var }'

awk -F ":" -v label="Users home directory:" '{print label, $1, $6}' /etc/passwd
```

```bash
# Print users with UID >= 100, then users with UID between 100 and 300.
awk -F ":" -v user="username:" -v uid="100" '$3 >= uid {print user, $1, $3}' /etc/passwd
awk -F ":" -v user="username:" -v uid="100" -v uidlow="300" '$3 >= uid && $3 <= uidlow {print user, $1, $3}' /etc/passwd
```

### using awk-file

You can use an awk program file, but shell expansions such as globbing and command substitution are not available inside awk unless explicitly invoked.

```awk
# hello.awk: executable awk script.
#!/usr/bin/env awk -f
BEGIN {
  print "hello"
}
```

```bash
# Run an inline awk program from Bash.
#!/usr/bin/env bash

awk -v hello="Hello" 'BEGIN {
  print hello
}'
```

## sed

`sed` processes text from the keyboard, files, or pipes and writes transformed output to stdout by default. It is useful for line-based edits, filtering, deletion, and simple substitutions.

```bash
# Print each input line twice because sed prints automatically and the p command prints explicitly.
sed 'p'
```

Use `-n` to suppress automatic printing.

```bash
# Print only the second line.
sed -n '2p' filename.txt
```

Delete lines with `d`.

```bash
# Delete one line or a range of lines and print the remaining output.
sed '2d' filename.txt
sed '2,5d' filename.txt
```

Use `-i` for in-place edits.

```bash
# Delete lines 2 through 5 in-place.
sed -i '2,5d' filename.txt
```

Search patterns usually use `/pattern/` followed by a command such as `p`.

```bash
# Search for root-like patterns in /etc/passwd.
sed -n '/broot/p' /etc/passwd

# Use a word boundary around root.
sed -n '/\broot\b/p' /etc/passwd

# Use -e for multiple sed expressions.
sed -n -e '/\broot\b/p' -e '/\bsunil\b/p' /etc/passwd

# Delete root lines and print sunil lines while editing /tmp/passwd in-place.
sed -i -e '/\broot\b/d' -e '/\bsunil\b/p' /tmp/passwd
```

## Common Pitfalls

- Forgetting to quote variables, especially paths or array elements that contain spaces.
- Ignoring exit codes in scripts used by cron, CI, or deployment automation.
- Using pipelines without `set -o pipefail`.
- Using `eval` with untrusted input.
- Editing files in place with `sed -i` without a backup or test run.
- Parsing structured formats such as JSON or YAML with fragile `grep | awk | sed` chains when a real parser is available.
- Returning values through function exit codes instead of stdout. Exit codes should indicate success or failure, not large numeric data.

## Interview Questions

- What do stdin, stdout, and stderr map to?
- Why does redirection order matter in `2>&1 > file`?
- What does `set -euo pipefail` do?
- Why can pipelines hide failures?
- What is the difference between `"${array[*]}"` and `"${array[@]}"`?
- How does `${path##*/}` work?
- When would you use awk instead of sed?
- What is `NR` and `NF` in awk?
- What does `sed -n` do?
- Why is `eval` risky?

# Interview Questions

## TL;DR

This FAQ is a Bash interview and practice bank. The goal is to recognize common scripting patterns, explain why they work, and avoid the small mistakes that cause production automation to fail silently. For SRE and DevOps work, focus on quoting, input validation, exit codes, safe file handling, and predictable output.

[Bash cheat sheet](https://devhints.io/bash)

See also: [Bash overview](#bash-overview), [HackerRank Bash practice](#hackerrank), [Linux admin basics](basics.md), and [Linux troubleshooting](../../sre/troubleshooting/linux.md).

```mermaid
flowchart TD
    A[Bash interview question] --> B[Understand input]
    B --> C[Validate and quote]
    C --> D[Loop or transform]
    D --> E[Print result]
    E --> F[Return meaningful exit code]
```

## list files in directory

Use `-f` to print only regular files. Quote variables because paths may contain spaces.

```bash
# Print regular files directly under /etc.
for item in /etc/*; do
  if [[ -f "${item}" ]]; then
    echo "${item}"
  fi
done
```

## sum of integers

Use arithmetic expansion instead of `expr` for simple integer math. Validate that exactly two arguments were passed before using them.

```bash
# Sum two integer arguments after validating argument count.
#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" -ne 2 ]]; then
  echo "Usage: $(basename "$0") <arg1> <arg2>" >&2
  exit 1
fi

a="$1"
b="$2"
sum=$((a + b))
echo "Result=${sum}"
```

## traverse array using len

Bash arrays are zero-indexed. `"${array[@]}"` preserves each element as a separate word, which is usually what you want.

```bash
# Show array length, elements, indexes, and indexed traversal.
array=("1" "2")
echo "${#array[*]}"

echo "${array[0]}"

for item in "${array[@]}"; do
  echo "${item}"
done

for index in "${!array[@]}"; do
  echo "${index}"
done

len="${#array[@]}"
for ((i = 0; i < len; i++)); do
  echo "index:${i},item:${array[$i]}"
done
```

More array operations:

```bash
# Demonstrate common indexed array operations.
Fruits=("Apple" "Banana" "Orange")
echo "${Fruits[0]}"
echo "${Fruits[-1]}"
echo "${Fruits[@]}"
echo "${#Fruits[@]}"
echo "${#Fruits[0]}"
echo "${Fruits[@]:1:2}"
echo "${!Fruits[@]}"

Fruits=("${Fruits[@]}" "Watermelon")
Fruits+=("Watermelon")
Fruits=("${Fruits[@]/Ap*/}")
unset 'Fruits[2]'
Fruits=("${Fruits[@]}")

Veggies=("Carrot" "Peas")
Fruits=("${Fruits[@]}" "${Veggies[@]}")
mapfile -t lines < "logfile"

for i in "${Fruits[@]}"; do
  echo "$i"
done
```

## traversing dicts

Bash associative arrays act like dictionaries. They require Bash 4 or newer.

```bash
# Create and traverse a Bash associative array.
declare -A sounds
sounds[dog]="bark"
sounds[cow]="moo"
sounds[bird]="tweet"
sounds[wolf]="howl"

echo "${sounds[dog]}"
echo "${sounds[@]}"
echo "${!sounds[@]}"
echo "${#sounds[@]}"
unset 'sounds[dog]'

for val in "${sounds[@]}"; do
  echo "$val"
done

for key in "${!sounds[@]}"; do
  echo "$key=${sounds[$key]}"
done
```

## diff between $@ and $*

`$*` and `$@` are identical when unquoted: both expand into positional arguments and then undergo word splitting. Quoted, they behave differently. `"$*"` expands to one word containing all arguments joined by the first character of `IFS`, while `"$@"` expands to separate quoted words, preserving argument boundaries.

In short, use `"$@"` when forwarding script arguments to another function or command.

```bash
# Demonstrate how $*, $@, "$*", and "$@" handle arguments with spaces.
#!/usr/bin/env bash

for i in $*; do
  echo "without quotes \$*: $i"
done

for i in $@; do
  echo "without quotes \$@: $i"
done

for i in "$*"; do
  echo "with quotes \"\$*\": $i"
done

for i in "$@"; do
  echo "with quotes \"\$@\": $i"
done

# ./specialvars.sh 1 2 "3 4"
```

## concat two str

Concatenate strings by placing variables next to each other or by appending inside a loop.

```bash
# Concatenate two scalar strings.
a="Sunil"
b="Kumar"
echo "${a} ${b}"
echo "${a}${b}"
```

```bash
# Concatenate array elements into one string.
array=("Sunil" "kumar")
strnew=""

for i in "${array[@]}"; do
  strnew+="${i}"
done

echo "${strnew}"
```

## function defn and args

Functions receive arguments through `$1`, `$2`, and so on, just like scripts.

```bash
# Define a function and pass the first script argument to it.
#!/usr/bin/env bash

f1() {
  echo "Hello $1"
}

f1 "$1"
```

## func return value

Bash function return codes should represent success or failure. To return text or numeric data, print it and capture stdout with command substitution.

```bash
# Capture function output in a variable.
#!/usr/bin/env bash

f1() {
  echo "Hello $1"
}

retval="$(f1 "$1")"
echo "${retval}"
```

## file types

File test operators let scripts check file type and permissions before acting.

| Operator | Description | Example |
| -------- | ----------- | ------- |
| `-b file` | Checks if file is a block special file. | `[ -b "$file" ]` |
| `-c file` | Checks if file is a character special file. | `[ -c "$file" ]` |
| `-d file` | Checks if file is a directory. | `[ -d "$file" ]` |
| `-f file` | Checks if file is a regular file. | `[ -f "$file" ]` |
| `-g file` | Checks if file has SGID set. | `[ -g "$file" ]` |
| `-k file` | Checks if file has sticky bit set. | `[ -k "$file" ]` |
| `-p file` | Checks if file is a named pipe. | `[ -p "$file" ]` |
| `-t fd` | Checks if file descriptor is associated with a terminal. | `[ -t 1 ]` |
| `-u file` | Checks if file has SUID set. | `[ -u "$file" ]` |
| `-r file` | Checks if file is readable. | `[ -r "$file" ]` |
| `-w file` | Checks if file is writable. | `[ -w "$file" ]` |
| `-x file` | Checks if file is executable. | `[ -x "$file" ]` |
| `-s file` | Checks if file has size greater than 0. | `[ -s "$file" ]` |
| `-e file` | Checks if file exists. | `[ -e "$file" ]` |

```bash
# Check whether FILE is a regular file.
test -f "${FILE}" && echo "File exists"
[ -f "${FILE}" ] && echo "File exists"
[[ -f "${FILE}" ]] && echo "File exists"
```

## odd/even

Brace expansion can generate numeric sequences, and arithmetic expansion can sum them.

```bash
# Print and sum odd and even numbers.
for i in {0..10..2}; do
  echo "${i}"
done

evensum=0
for i in {0..5..2}; do
  evensum=$((evensum + i))
done
echo "${evensum}"

for i in {1..10..2}; do
  echo "${i}"
done

oddsum=0
for i in {1..5..2}; do
  oddsum=$((oddsum + i))
done
echo "${oddsum}"
```

## reverse string

Reverse a string with Bash slicing or with `rev`.

```bash
# Reverse a string using Bash substring extraction.
s="sunil"
revstr=""

for ((i = ${#s} - 1; i >= 0; i--)); do
  revstr+="${s:$i:1}"
done

echo "${revstr}"

# Reverse a string with rev.
echo "${s}" | rev
rev <<< "${s}"
```

## for and while

Use `for` when the iteration space is known. Use `while` when looping until a condition changes.

```bash
# Print numbers with for and while loops.
for ((i = 1; i <= 10; i++)); do
  echo "$i"
done

i=0
while [[ "$i" -le 10 ]]; do
  echo "$i"
  ((i++))
done
```

## factorial

Factorial multiplies a number by every positive integer below it.

```bash
# Calculate factorial for a fixed counter value.
counter=5
factorial=1

while [[ "$counter" -gt 0 ]]; do
  factorial=$((factorial * counter))
  counter=$((counter - 1))
done

echo "${factorial}"
```

## reverse of num

Use modulo and integer division to reverse digits.

```bash
# Reverse the digits of an integer.
n=123456
revnum=0

while [[ "$n" -gt 0 ]]; do
  rem=$((n % 10))
  revnum=$((revnum * 10 + rem))
  n=$((n / 10))
done

echo "${revnum}"
```

## password strength

Password strength checks usually verify length and character classes. Real production password policy should be enforced by identity systems, PAM, or application auth rather than ad hoc shell scripts.

```bash
# Check basic password strength requirements.
password="${1:-}"

if [[ "${#password}" -lt 12 ]]; then
  echo "Weak: password must be at least 12 characters"
elif [[ ! "${password}" =~ [A-Z] ]]; then
  echo "Weak: password must include an uppercase letter"
elif [[ ! "${password}" =~ [a-z] ]]; then
  echo "Weak: password must include a lowercase letter"
elif [[ ! "${password}" =~ [0-9] ]]; then
  echo "Weak: password must include a number"
elif [[ ! "${password}" =~ [^a-zA-Z0-9] ]]; then
  echo "Weak: password must include a symbol"
else
  echo "Strong enough for this basic check"
fi
```

## line count in file

Use `while read` when you need to process each line. Use `wc -l` when you only need a count.

```bash
# Count lines in a file with a while loop.
file="$1"
count=0

while IFS= read -r _line; do
  ((count++))
done < "${file}"

echo "Count: ${count}"
```

## return lines from func

Print values from a function and capture stdout.

```bash
# Return a line count from a function via stdout.
count() {
  local file="$1"
  local count=0

  while IFS= read -r _line; do
    ((count++))
  done < "${file}"

  echo "${count}"
}

echo "Count: $(count "$1")"
```

## discard comments in file

Skip lines that start with `#`.

```bash
# Print non-comment lines from ./passwd.
while IFS= read -r line; do
  [[ "${line}" = \#* ]] && continue
  printf '%s\n' "${line}"
done < ./passwd
```

## retain the last 50 lines in logfile

This pattern trims a log file to a fixed number of recent lines. It must be run carefully because it overwrites the original log file.

```bash
# Keep only the last N lines of /var/log/messages.
#!/usr/bin/env bash
set -euo pipefail

LOG_DIR="/var/log"
ROOT_UID=0
DEFAULT_LINES=50
E_WRONGARGS=85
E_XCD=86
E_NONROOT=87

if [[ "${UID}" -ne "${ROOT_UID}" ]]; then
  echo "Must be root to run this script!" >&2
  exit "${E_NONROOT}"
fi

case "${1:-}" in
  "") lines="${DEFAULT_LINES}" ;;
  *[!0-9]*) echo "Usage: $(basename "$0") #lines_to_cleanup" >&2; exit "${E_WRONGARGS}" ;;
  *) lines="$1" ;;
esac

cd "${LOG_DIR}" || {
  echo "Cannot change to directory" >&2
  exit "${E_XCD}"
}

tail -n "${lines}" messages > messages.tmp
mv messages.tmp messages

echo "Log files cleaned up"
```

## random num generator 200-500

`RANDOM` returns a pseudo-random integer between 0 and 32767. Use modulo arithmetic for simple labs, but prefer stronger randomness for security.

```bash
# Generate ten pseudo-random numbers between MIN and MAX.
#!/usr/bin/env bash

MIN=200
MAX=500
scope=$((MAX - MIN + 1))

if [[ "${scope}" -le 0 ]]; then
  echo "Error: MAX less than MIN" >&2
  exit 1
fi

for _ in {1..10}; do
  result=$((RANDOM % scope + MIN))
  echo "Random number between Min/Max: ${result}"
done
```

## email disk alert

This script checks disk usage and sends an alert when usage crosses thresholds. The critical check should run before warning because `95` is also greater than `90`.

```bash
# Alert when filesystem usage crosses warning or critical thresholds.
#!/usr/bin/env bash
set -euo pipefail

WARNING=90
CRITICAL=95
EMAIL="<youremailid>"

df -H | awk 'NR > 1 && $1 !~ /^\/dev\/loop/ && $1 != "tmpfs" && $1 != "udev" { print $5, $1 }' |
while read -r use partition; do
  usep="${use%\%}"

  if [[ "${usep}" -ge "${CRITICAL}" ]]; then
    echo "CRITICAL: Require immediate attention on ${partition} - ${usep}%"
    echo "Disk ${partition} is ${usep}% full" | mail -s "Alert: Critical disk usage" "${EMAIL}"
  elif [[ "${usep}" -ge "${WARNING}" ]]; then
    echo "WARNING: Running out of space ${partition} - ${usep}%"
  fi
done
```

## fibonacci series

Do not return Fibonacci values through function exit codes because exit codes are limited to 0-255. Print the value instead.

```bash
# Print the first 20 Fibonacci numbers.
#!/usr/bin/env bash

f0=0
f1=1

echo "0: ${f0}"
echo "1: ${f1}"

for count in $(seq 2 20); do
  f2=$((f0 + f1))
  echo "${count}: ${f2}"
  f0="${f1}"
  f1="${f2}"
done
```

Infinite Fibonacci stream:

```bash
# Print Fibonacci numbers until interrupted.
#!/usr/bin/env bash

fibonacci() {
  echo "$(($1 + $2))"
}

F0=0
F1=1
count=0

while :; do
  echo "${count}: ${F0}"
  F2="$(fibonacci "${F0}" "${F1}")"
  F0="${F1}"
  F1="${F2}"
  ((count++))
  sleep 0.1
done
```

## del last line in multiple files

Avoid using interactive editors in scripts. `sed -i '$d'` deletes the final line in place.

```bash
# Delete the last line from every regular file under sub/.
for file in sub/*; do
  if [[ -f "${file}" ]]; then
    sed -i '$d' "${file}"
  fi
done
```

## replace string multiple places in multiple files

Use `sed -i` for in-place replacement. Test without `-i` first if the change is risky.

```bash
# Replace 2018 with 2019 in every regular file in the current directory.
for file in ./*; do
  if [[ -f "${file}" ]]; then
    sed -i 's/2018/2019/g' "${file}"
  fi
done
```

## verify string not null

Use `-n` to check for non-empty strings. Trim whitespace if a single space should count as empty.

```bash
# Check whether strings contain non-space content.
str1="Not Null"
str2=" "
str3=""
message="is not null nor a space"

for name in str1 str2 str3; do
  value="${!name}"
  if [[ -n "${value}" && "${value}" != " " ]]; then
    echo "${name} ${message}"
  fi
done
```

## Read contents in a file line by line

Prefer `while read` for line-by-line processing because command substitution splits on whitespace.

```bash
# Read hosts.txt one line at a time.
while IFS= read -r host; do
  echo "${host}"
done < hosts.txt
```

## bash substitutions

Parameter expansion can substitute defaults, assign defaults, conditionally expand values, and fail with an error message.

```bash
# Demonstrate common Bash substitution forms.
v1=1
echo "substitute value of v1: ${v1}"

echo "${v2:-2}"
echo "Value not set for v2: ${v2:-}"

echo "${v3:=3}"
echo "value is assigned: ${v3}"

v4=1234
echo "value is substituted: ${v4:+44}"
echo "value is unchanged: ${v4}"

v5=5
echo "no error printed as v5 is set: ${v5:?5555}"

echo "print error if value is undefined:"
echo "${v6:?Value unable to find}"
```

## $* & $# example script

`$#` is the number of positional parameters. `"$@"` is usually the correct way to forward arguments.

```bash
# Print argument behavior for $*, $@, "$*", and "$@".
#!/usr/bin/env bash

echo "argument count: $#"

for i in $*; do
  echo "without quotes \$*: $i"
done

for i in $@; do
  echo "without quotes \$@: $i"
done

for i in "$*"; do
  echo "with quotes \"\$*\": $i"
done

for i in "$@"; do
  echo "with quotes \"\$@\": $i"
done
```

## design help menu

`getopts` is the standard Bash way to parse short options.

```bash
# Implement -h and -v flags with getopts.
#!/usr/bin/env bash

help() {
  echo "Syntax: ./script [-h|-v]"
  echo
  echo "options:"
  echo "-h  Print this help."
  echo "-v  Print software version and exit."
}

while getopts ":hv" option; do
  case "${option}" in
    h) help; exit 0 ;;
    v) echo "12.10.10"; exit 0 ;;
    *) echo "Error: Invalid Option" >&2; exit 1 ;;
  esac
done
```

Another compact help pattern reads specially marked comments from the script itself.

```bash
# Print inline help comments or a version string.
[[ -z "${1:-}" ]] && grep "^#:" "$0" | sed -e 's/#://' && exit
[[ "${1}" == "-h" ]] && grep "^#:" "$0" | sed -e 's/#://' && exit
[[ "${1}" == "-v" ]] && echo "12.10.10" || { echo "Error: Invalid Option"; exit 1; }
```

## log

Redirect stdout and stderr to a log file, while keeping original descriptors available for restoration.

```bash
# Redirect script output to log.out and write timestamped log messages.
#!/usr/bin/env bash

exec 3>&1 4>&2
trap 'exec 2>&4 1>&3' EXIT
exec 1>log.out 2>&1

log() {
  local msg="$1"
  local date
  date="$(date '+%b %e %H:%M:%S')"
  echo "INFO: ${date} ${msg}"
}

log "Hello World"
log "Alice and Bob want to talk to each other in secure communication"
```

## design calculator

Use arithmetic expansion instead of `expr` for basic math.

```bash
# Simple basic calculator for two integer arguments.
#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" -ne 2 ]]; then
  echo "Usage: ./calculator.sh <arg1> <arg2>" >&2
  exit 1
fi

a="$1"
b="$2"

echo "Sum: (${a}+${b})=$((a + b))"
echo "Difference: (${a}-${b})=$((a - b))"
echo "Multiplication: (${a}*${b})=$((a * b))"

if [[ "${b}" -eq 0 ]]; then
  echo "Division: cannot divide by zero" >&2
else
  echo "Division: (${a}/${b})=$((a / b))"
fi
```

## seq numbers

There are multiple ways to print a numeric sequence.

### first method

```bash
# Print 1 through 3 with a while loop.
i=1
while [[ "$i" -le 3 ]]; do
  echo "$i"
  i=$((i + 1))
done
```

### second method

```bash
# Print 1 through 3 by reading seq output.
seq 1 3 | while read -r i; do
  echo "$i"
done
```

### third method

```bash
# Print 1 through 3 with command substitution.
for i in $(seq 1 3); do
  echo "$i"
done
```

## Common Pitfalls

- Forgetting quotes around variables and array expansions.
- Using function return codes to carry numeric results larger than 255.
- Reading files with `for item in $(cat file)` and losing whitespace.
- Running `sed -i` on many files without testing first.
- Checking warning thresholds before critical thresholds.
- Using `htpasswd -c`, `eval`, or destructive shell flags without understanding side effects.
- Writing scripts that print errors to stdout instead of stderr.

## Interview Questions

- Why is `"$@"` usually safer than `"$*"`?
- How do you iterate over array indexes in Bash?
- What is an associative array?
- What is the difference between stdout and stderr?
- Why should line-by-line file reading use `while IFS= read -r line`?
- How do you test whether a path is a regular file?
- Why should scripts quote file paths?
- How do you safely check disk usage thresholds?
- Why should function data be returned through stdout instead of `return`?
- What makes `sed -i` risky?


# Hackerrank

## TL;DR

HackerRank shell problems are good drills for standard Unix text-processing tools. Most solutions read from stdin, transform lines, and write to stdout, so the important skill is choosing the smallest correct command and understanding delimiters, fields, character positions, and sort order. For SRE work, these same tools are useful for log triage, quick data cleanup, incident investigation, and shell pipelines.

See also: [Bash overview](#bash-overview), [Scripting FAQ](#interview-questions_1), [Linux admin basics](basics.md), and [Linux troubleshooting](../../sre/troubleshooting/linux.md).

```mermaid
flowchart LR
    A[stdin] --> B[cut/head/paste/sort/tail/tr/uniq]
    B --> C[stdout]
    C --> D[Next pipeline stage or answer]
```

## cut

`cut` extracts characters or fields from each input line. Use `-c` for character positions and `-f` for tab-delimited fields. Use `-d` when fields are separated by a delimiter other than tab.

Print the 3rd character from each line as a new line of output.

```bash
# Print character 3 from each input line.
cut -c3
```

Display the 2nd and 7th character from each line of text.

```bash
# Print characters 2 and 7 from each input line.
cut -c2,7
```

Display a range of characters starting at the 2nd position of a string and ending at the 7th position, both positions included.

```bash
# Print characters 2 through 7 from each input line.
cut -c2-7
```

Given a tab-delimited file with several columns, or TSV format, print the first three fields.

```bash
# Print fields 1 through 3 from tab-delimited input.
cut -f1-3
```

Print the characters from thirteenth position to the end.

```bash
# Print from character 13 through the end of each line.
cut -c13-
```

For each input sentence, identify and display its fourth word. Assume that the space (` `) is the only delimiter between words.

```bash
# Use a space delimiter and print field 4.
cut -d" " -f4
```

The output should contain `N` lines. For each input sentence, identify and display its first three words. Assume that the space (` `) is the only delimiter between words.

```bash
# Use a space delimiter and print fields 1 through 3.
cut -d" " -f1-3
```

For each line in the input, print the fields from the second field to the last field.

```bash
# Print from tab-delimited field 2 through the end.
cut -f2-
```

## head

`head` prints the beginning of input. It can count lines or bytes/characters depending on flags and platform behavior.

Output the first 20 lines of the given text file.

```bash
# Print the first 20 lines.
head -20
```

Output the first 20 characters of the text file.

```bash
# Print the first 20 bytes/characters from input.
head -c20
```

Display the lines from line number 12 to 22, both inclusive, for the input file.

Hint: first display the first 22 lines and then tail the last 11 lines.

```bash
# Print lines 12 through 22 by combining head and tail.
head -22 | tail -11
```

## paste

`paste` merges lines from files or stdin. With `-s`, it serializes all input lines into one line. With multiple `-` operands, it reads multiple columns from stdin.

Replace the newlines in the input file with semicolons.

```bash
# Join all input lines into one semicolon-delimited line.
paste -d";" -s
```

Restructure the file so that three consecutive rows are folded into one line and separated by semicolons.

```bash
# Fold each group of three input lines into one semicolon-delimited row.
paste -d ";" - - -
```

The delimiter between consecutive rows of data has been transformed from newline to tab. The delimiter option is not necessary because tab is the default delimiter of `paste`.

```bash
# Join all input lines into one tab-delimited line.
paste -s
```

Restructure the file so that every group of three consecutive rows is folded into one line and separated by tabs.

```bash
# Fold each group of three input lines into one tab-delimited row.
paste - - -
```

## sort

`sort` orders input lines. Use `-n` for numeric comparison, `-r` for reverse order, `-k` for key/field selection, and `-t` for delimiter selection.

Output the text file with the lines reordered in lexicographical order.

```bash
# Sort lines alphabetically.
sort
```

Output the text file with the lines reordered in reverse lexicographical order.

```bash
# Sort lines alphabetically in reverse order.
sort -r
```

Output the text file with the lines reordered in numerically ascending order.

```bash
# Sort lines as numbers in ascending order.
sort -n
```

Output the text file with lines reordered in descending numeric order.

```bash
# Sort lines as numbers in descending order.
sort -n -r
```

Rearrange the rows of a tab-separated table in descending order by average temperature in January, the value in the second column.

```bash
# Sort tab-delimited rows by numeric field 2 in descending order.
sort -k2 -n -r -t$'\t'
```

Sort the data in ascending order of the average monthly temperature in January, the second column, in a TSV file.

```bash
# Sort tab-delimited rows by numeric field 2 in ascending order.
sort -n -k2 -t$'\t'
```

Sort the data in descending order of the average monthly temperature in January when fields are pipe-delimited.

```bash
# Sort pipe-delimited rows by numeric field 2 in descending order.
sort -k2 -n -r -t '|'
```

## tail

`tail` prints the end of input. It is useful for logs, recent records, and combining with `head` to select a range.

Output the last 20 lines of the text file.

```bash
# Print the last 20 lines.
tail -20
```

Display the last 20 characters of an input file.

```bash
# Print the last 20 bytes/characters from input.
tail -c20
```

## tr

`tr` translates, deletes, or squeezes characters. It works on character streams, not fields or regex-style words.

Output the text with all parentheses `()` replaced with box brackets `[]`.

```bash
# Translate opening/closing parentheses to opening/closing square brackets.
tr "()" "[]"
```

In a given fragment of text, delete all lowercase characters `a-z`.

```bash
# Delete lowercase letters.
tr -d "a-z"
```

Replace all sequences of multiple spaces with just one space.

```bash
# Squeeze repeated spaces into a single space.
tr -s " "
```

## uniq

`uniq` filters adjacent duplicate lines. It only detects consecutive duplicates, so use `sort | uniq` when duplicates may be separated.

Given a text file, remove consecutive repetitions of any line.

```bash
# Collapse adjacent duplicate lines.
uniq
```

Given a text file, count the number of times each line repeats itself. Only consider consecutive repetitions. Display the space-separated count and line, respectively. There should not be leading or trailing spaces.

```bash
# Count adjacent duplicates and remove leading alignment spaces from uniq output.
uniq -c | cut -c7-
```

Compare consecutive lines in a case-insensitive manner. If a line `X` is followed by case variants, the output should count all of them as the same, but display only the first form.

```bash
# Count adjacent duplicates case-insensitively and normalize uniq output spacing.
uniq -i -c | cut -c7-
```

Given a text file, display only lines which are not followed or preceded by identical replications.

```bash
# Print only lines that are unique relative to adjacent lines.
uniq -u
```

## Common Pitfalls

- Forgetting that most HackerRank shell commands read from stdin by default.
- Using `cut -f` on space-delimited data without `-d" "`.
- Expecting `uniq` to remove non-adjacent duplicates without sorting first.
- Using lexicographic sort when numeric sort is required.
- Forgetting that `paste - - -` groups three input lines at a time.
- Treating `tr` like a regex engine; it works on characters and character sets.

## Interview Questions

- What is the difference between `cut -c` and `cut -f`?
- Why does `cut -f` default to tab-delimited input?
- How do you print lines 12 through 22 using `head` and `tail`?
- What does `paste -s` do?
- How do you sort numerically by the second field?
- Why does `uniq` only remove adjacent duplicates?
- What does `tr -s " "` do?
- When would you use `sort | uniq` instead of `uniq` alone?

## Key Takeaways

These commands are small, but they compose into powerful pipelines. Learn what each tool expects as input, what it writes to stdout, and how delimiters or ordering affect correctness.

For SRE work, the same skills apply to log files, command output, CSV/TSV snippets, and quick incident summaries. Prefer the simplest pipeline that is correct and readable.

See also: [Bash overview](#bash-overview), [Scripting FAQ](#interview-questions_1), [Linux admin basics](basics.md), and [Linux troubleshooting](../../sre/troubleshooting/linux.md).


## Key Takeaways

Most Bash interview questions are really about safe shell habits: quote variables, validate inputs, preserve argument boundaries, use arithmetic expansion, and make failures visible.

For SRE work, prefer scripts that are boring, explicit, and easy to debug. A clever one-liner is useful at a terminal; a production script should be readable six months later during an incident.

See also: [Bash overview](#bash-overview), [HackerRank Bash practice](#hackerrank), [Linux admin basics](basics.md), and [Linux troubleshooting](../../sre/troubleshooting/linux.md).


Bash is powerful because it composes Linux commands quickly. It is dangerous for the same reason: small quoting, redirection, and exit-code mistakes can have large effects.

For SRE-grade scripting, prefer strict mode, explicit validation, quoted variables, meaningful logs, clear exit codes, and focused use of awk/sed for text streams. When data becomes structured or logic becomes complex, move to Python, Go, or a purpose-built tool.

See also: [Scripting FAQ](#interview-questions_1), [HackerRank Bash practice](#hackerrank), [Linux admin basics](basics.md), and [Linux troubleshooting](../../sre/troubleshooting/linux.md).
