# Lab Assignment L5：编写你自己的 Unix Shell

CS 213，2002 年秋季  
布置时间：10 月 24 日，截止时间：10 月 31 日（周四）11:59PM

Harry Bovik (bovik@cs.cmu.edu) 是本次作业的负责人。

### 引言

本次作业的目的是让你更熟悉 process control（进程控制）和 signalling（信号）这两个核心概念。你将通过编写一个支持 job control（作业控制）的简单 Unix shell 程序来完成这一目标。

### 安排

你最多可以两人一组完成这项作业。唯一的提交方式是电子提交。所有澄清与修订都会发布在课程网页上。

### 讲义文件说明

> SITE-SPECIFIC：在这里插入一段说明，解释教师应如何把 `shlab-handout.tar` 发给学生。下面是我们在 CMU 使用的说明。

先把文件 `shlab-handout.tar` 复制到你准备完成实验的受保护目录（实验目录）中。然后执行以下操作：

- 输入命令 `tar xvf shlab-handout.tar` 解开 tar 文件。
- 输入命令 `make`，编译并链接一些测试例程。
- 在 `tsh.c` 文件顶部的头部注释中填写你的组员姓名和 Andrew ID。

查看 `tsh.c`（tiny shell）文件时，你会发现它已经包含了一个简单 Unix shell 的功能骨架。为了帮助你开始，我们已经实现了一些相对没那么有趣的函数。你的任务是补全下面列出的其余空函数。为了让你有个大致概念，我们还附上了我们的参考解中这些函数的近似代码行数（其中包含了很多注释）：

- `eval`：主例程，负责解析并解释命令行。[70 行]
- `builtin_cmd`：识别并解释内建命令 `quit`、`fg`、`bg` 和 `jobs`。[25 行]
- `do_bgfg`：实现 `bg` 和 `fg` 两个内建命令。[50 行]
- `waitfg`：等待一个前台作业完成。[20 行]
- `sigchld_handler`：捕获 `SIGCHILD` 信号。[80 行]
- `sigint_handler`：捕获 `SIGINT (ctrl-c)` 信号。[15 行]
- `sigtstp_handler`：捕获 `SIGTSTP (ctrl-z)` 信号。[15 行]

每次你修改 `tsh.c` 后，都执行一次 `make` 重新编译。要运行你的 shell，在命令行输入 `tsh`：

```text
unix> ./tsh
tsh> [type commands to your shell here]
```

### Unix Shell 总体概念

shell 是一个交互式命令行解释器，它代表用户运行程序。shell 会不断重复这样的循环：打印提示符、在 `stdin` 上等待一行命令、然后根据命令内容执行相应动作。

命令行是一串以空白字符分隔的 ASCII 文本单词。命令行中的第一个单词要么是某个内建命令的名字，要么是一个可执行文件的路径名。其余单词则是命令行参数。如果第一个单词是内建命令，shell 会立即在当前进程中执行它；否则，shell 会把它当成一个可执行程序的路径，先 `fork` 出子进程，再在子进程上下文中加载并运行这个程序。由于解释同一条命令行而创建出来的这些子进程，统称为一个 job（作业）。更一般地说，一个 job 甚至可以由多个通过 Unix pipes 连接起来的子进程构成。

如果命令行以一个 `&` 结束，那么这个 job 将在后台运行，也就是说 shell 不会等待它终止，而是立即打印提示符并等待下一条命令。否则，这个 job 会在前台运行，也就是说 shell 会等待它终止之后再继续读取下一条命令。因此，在任意时刻，最多只会有一个 job 运行在前台；但后台可以同时运行任意多个 jobs。

例如，输入命令：

`tsh> jobs`

会让 shell 执行内建的 `jobs` 命令。输入下面这条命令：

`tsh> /bin/ls -l -d`

会在前台运行 `ls` 程序。按照约定，当该程序开始执行其 `main` 例程：

`int main(int argc, char *argv[])`

时，参数 `argc` 和 `argv` 应具有以下值：

- `argc == 3`
- `argv[0] == '/bin/ls'`
- `argv[1] == '-l'`
- `argv[2] == '-d'`

或者，输入下面这条命令：

`tsh> /bin/ls -l -d &`

则会让 `ls` 程序在后台运行。

Unix shell 支持 job control（作业控制）这一概念，它允许用户在前台和后台之间来回切换 jobs，并改变 job 中各进程的状态（运行、停止或终止）。按下 `ctrl-c` 会向前台 job 中的每个进程发送一个 `SIGINT` 信号；`SIGINT` 的默认动作是终止进程。类似地，按下 `ctrl-z` 会向前台 job 中的每个进程发送一个 `SIGTSTP` 信号；`SIGTSTP` 的默认动作是让进程进入 stopped 状态，直到它收到 `SIGCONT` 信号后才会继续。Unix shell 还提供若干支持 job control 的内建命令。例如：

- `jobs`：列出所有正在运行或已停止的后台作业。
- `bg <job>`：把一个已停止的后台作业变成继续运行的后台作业。
- `fg <job>`：把一个已停止或正在后台运行的作业切换为前台运行。
- `kill <job>`：终止一个作业。

### tsh 规范

你的 `tsh` shell 应具备以下特性：

- 提示符字符串必须是 `"tsh> "`。
- 用户输入的命令行应由一个名字和零个或多个参数构成，它们之间由一个或多个空格分隔。如果这个名字是内建命令，那么 `tsh` 应该立即处理它，然后继续等待下一条命令；否则，`tsh` 应把它当成可执行文件路径，并在一个初始子进程的上下文中加载和运行它。（在这里，术语 `job` 指的就是这个初始子进程。）
- `tsh` 不需要支持管道 `|` 或 I/O 重定向（`<` 和 `>`）。
- 按下 `ctrl-c`（或 `ctrl-z`）应向当前前台 job 以及该 job 的所有后代进程发送 `SIGINT`（或 `SIGTSTP`）信号。如果当前没有前台作业，则该信号不应产生任何效果。
- 如果命令行以 `&` 结尾，则 `tsh` 应让该 job 在后台运行；否则应让它在前台运行。
- 每个 job 都可以用 process ID（PID）或 job ID（JID）来标识。JID 是由 `tsh` 分配的正整数。在命令行中，JID 应该以前缀 `%` 表示。例如，`"%5"` 表示 JID 5，而 `"5"` 表示 PID 5。（我们已经为你提供了操纵 job list 所需的全部例程。）
- `tsh` 应支持以下内建命令：

  - `quit`：终止 shell。
  - `jobs`：列出所有后台作业。
  - `bg <job>`：向 `<job>` 发送 `SIGCONT` 使其继续执行，并放到后台运行。`<job>` 可以是 PID，也可以是 JID。
  - `fg <job>`：向 `<job>` 发送 `SIGCONT` 使其继续执行，并放到前台运行。`<job>` 可以是 PID，也可以是 JID。

- `tsh` 必须回收全部 zombie 子进程。如果某个 job 因为收到它没有捕获的信号而终止，那么 `tsh` 应识别这一事件，并打印一条消息，其中包含该 job 的 PID 以及引发终止的信号描述。

### 检查你的工作

我们提供了一些工具来帮助你检查自己的实现。

参考解。Linux 可执行文件 `tshref` 是这个 shell 的参考实现。当你对 shell 应该如何表现存在疑问时，请运行它。除了 PID 会因为每次运行不同而变化外，你的 shell 输出应与参考解完全一致。

Shell driver。程序 `sdriver.pl` 会把某个 shell 当成子进程执行，然后按照 trace file 中的描述向它发送命令和信号，并捕获、显示 shell 的输出。

使用 `-h` 参数可以查看 `sdriver.pl` 的用法：

```text
unix> ./sdriver.pl -h
Usage: sdriver.pl [-hv] -t <trace> -s <shellprog> -a <args>
Options:
-h
Print this message
-v
Be more verbose
-t <trace>
Trace file
-s <shell>
Shell program to test
-a <args>
Shell arguments
-g
Generate output for autograder
```

我们还提供了 16 个 trace files（`trace{01-16}.txt`），你将结合 shell driver 一起使用它们来测试自己 shell 的正确性。编号较小的 trace file 只做很简单的测试，编号较大的 trace file 则包含更复杂的场景。

例如，如果要使用 `trace01.txt` 来测试你的 shell，可以输入：

```text
unix> ./sdriver.pl -t trace01.txt -s ./tsh -a "-p"
```

（其中 `-a "-p"` 参数告诉你的 shell 不要打印提示符），或者执行：

```text
unix> make test01
```

类似地，如果想把自己的结果与参考 shell 进行比较，可以使用：

```text
unix> ./sdriver.pl -t trace01.txt -s ./tshref -a "-p"
```

或者：

```text
unix> make rtest01
```

为了方便你参考，`tshref.out` 给出了参考解在所有 traces 上的输出结果。相比手动对每个 trace file 都运行一次 shell driver，这通常会更省事。

这些 trace files 的一个优点是：它们产生的输出，与直接交互式运行你的 shell 时会得到的输出是相同的（除了最开始会有一条注释说明当前 trace 文件）。例如：

`bass> make test15 ./sdriver.pl -t trace15.txt -s ./tsh -a "-p" # # trace15.txt - Putting it all together # tsh> ./bogus ./bogus: Command not found. tsh> ./myspin 10 Job (9721) terminated by signal 2 tsh> ./myspin 3 & [1] (9723) ./myspin 3 & tsh> ./myspin 4 & [2] (9725) ./myspin 4 & tsh> jobs [1] (9723) Running ./myspin 3 & [2] (9725) Running ./myspin 4 & tsh> fg %1 Job [1] (9723) stopped by signal 20 tsh> jobs [1] (9723) Stopped ./myspin 3 & [2] (9725) Running ./myspin 4 & tsh> bg %3 %3: No such job tsh> bg %1 [1] (9723) ./myspin 3 & tsh> jobs [1] (9723) Running ./myspin 3 & [2] (9725) Running ./myspin 4 & tsh> fg %1 tsh> quit bass>`

### 提示

- 仔细阅读教材第 8 章（Exceptional Control Flow）的每一个字。
- 用 trace files 来驱动你的 shell 开发。从 `trace01.txt` 开始，先确保你的 shell 输出与参考 shell 完全一致；然后再继续处理 `trace02.txt`，以此类推。
- `waitpid`、`kill`、`fork`、`execve`、`setpgid` 和 `sigprocmask` 这些函数会非常有用。`waitpid` 的 `WUNTRACED` 和 `WNOHANG` 选项同样值得熟悉。
- 当你实现 signal handlers 时，一定要把 `SIGINT` 和 `SIGTSTP` 发送给整个前台进程组。也就是说，在调用 `kill` 时，参数里应该传 `-pid` 而不是 `pid`。`sdriver.pl` 会专门测试这个错误。
- 本作业中一个较难的点，是决定 `waitfg` 和 `sigchld_handler` 之间如何分工。我们推荐如下方式：

  - 在 `waitfg` 中，用围绕 `sleep` 的 busy loop。
  - 在 `sigchld_handler` 中，严格只调用一次 `waitpid`。

虽然别的写法也是可能的，比如在 `waitfg` 和 `sigchld_handler` 中都调用 `waitpid`，但那样通常会让逻辑变得非常混乱。把所有 reaping（回收子进程）的工作都放在 handler 中，会更简单。

- 在 `eval` 中，父进程必须在 `fork` 之前用 `sigprocmask` 屏蔽 `SIGCHLD`，然后在调用 `addjob` 把子进程加入 job list 之后，再次用 `sigprocmask` 解除屏蔽。由于子进程会继承父进程被屏蔽的信号集合，所以子进程在执行新程序之前，也必须先解除 `SIGCHLD` 的屏蔽。

父进程之所以要这样屏蔽 `SIGCHLD`，是为了避免一种 race condition（竞态条件）：子进程还没来得及被父进程通过 `addjob` 加入 job list，就先被 `sigchld_handler` 回收了，结果导致它已经从 job list 中被删掉。

- 像 `more`、`less`、`vi` 和 `emacs` 这样的程序会对终端设置做很多特殊处理。不要从你的 shell 中运行这些程序。请坚持使用简单的文本程序，例如 `/bin/ls`、`/bin/ps` 和 `/bin/echo`。

- 当你从标准 Unix shell 中运行自己的 shell 时，你的 shell 本身处于前台进程组。如果它再创建一个子进程，那么默认情况下，这个子进程也会属于同一个前台进程组。由于按下 `ctrl-c` 会向前台进程组中的每一个进程发送 `SIGINT`，这就意味着 `ctrl-c` 不仅会发给你 shell 创建的子进程，也会发给你的 shell 本身，这显然是不正确的。

解决方法如下：在 `fork` 之后、`execve` 之前，子进程应调用 `setpgid(0, 0)`，这样它会进入一个新的进程组，而该进程组的组 ID 就是它自己的 PID。这样一来，前台进程组里就只剩你的 shell 一个进程了。此时，当你输入 `ctrl-c`，shell 应该先捕获这个 `SIGINT`，然后再把它转发给正确的前台作业（更准确地说，是包含该前台作业的进程组）。

### 评分

你的成绩总分为 90 分，分布如下：

- 80 分 Correctness：16 个 trace files，每个 5 分。
- 10 分 Style：我们希望你写出良好的注释（5 分），并检查**每一个**系统调用的返回值（5 分）。

你的 shell 解答会在 Linux 机器上进行正确性测试，使用的正是实验目录中提供的同一套 shell driver 和 trace files。除了以下两点外，你的 shell 在这些 traces 上的输出应与参考 shell 完全一致：

- PIDs 可以不同，而且实际也一定会不同。
- `trace11.txt`、`trace12.txt` 和 `trace13.txt` 中 `/bin/ps` 命令的输出会随着不同运行而变化。不过，其中任何 `mysplit` 进程的运行状态应该保持一致。

### 提交说明

> SITE-SPECIFIC：在这里插入一段说明，解释学生应如何提交自己的 `tsh.c` 文件。下面是我们在 CMU 使用的说明。

- 请确认你已经在 `tsh.c` 的头部注释里写上自己的姓名和 Andrew ID。
- 创建一个如下格式的 team name：

  - 如果你独自完成，格式应为 `"ID"`，其中 `ID` 是你的 Andrew ID。
  - 如果你是两人组队，格式应为 `"ID1+ID2"`，其中 `ID1` 是第一位组员的 Andrew ID，`ID2` 是第二位组员的 Andrew ID。

我们要求你这样命名 team name，是为了让自动评分器能够正确评测你的作业。

- 要提交你的 `tsh.c` 文件，请输入：

`make handin TEAM=teamname`

其中 `teamname` 就是上面描述的 team name。

- 如果提交之后你发现有错误，并且希望再交一个修订版，请输入：

`make handin TEAM=teamname VERSION=2`

之后每次重新提交，都继续增加版本号即可。

- 你应该通过查看下面这个目录来验证自己的提交：

`/afs/cs.cmu.edu/academic/class/15213-f01/L5/handin`

你对该目录拥有 `list` 和 `insert` 权限，但没有 `read` 或 `write` 权限。

祝你好运！
