# 15-213 Fall 20xx Lab Assignment L2: Defusing a Binary Bomb

# 15-213 Fall 20xx 实验作业 L2：拆除二进制炸弹

**Assigned:** Sept. 13  
**Due:** Friday Sept. 22

**布置时间：** 9 月 13 日  
**截止时间：** 9 月 22 日，星期五

Harry Bovik (bovik@cs.cmu.edu) is the lead person for this lab.

Harry Bovik（bovik@cs.cmu.edu）是本次实验的负责人。

## 1 Introduction

## 1 引言

The nefarious Dr. Evil has planted a slew of "binary bombs" on our class machines. A binary bomb is a program that consists of a sequence of phases. Each phase expects you to type a particular string on stdin. If you type the correct string, then the phase is defused and the bomb proceeds to the next phase. Otherwise, the bomb explodes by printing "BOOM!!!" and then terminating. The bomb is defused when every phase has been defused.

邪恶博士（Dr. Evil）在我们的课程机器上安装了大量“二进制炸弹（binary bombs）”。二进制炸弹是一个由一系列阶段组成的程序。每个阶段都会要求你在 stdin 中输入一个特定的字符串。如果你输入正确的字符串，那么该阶段就会被拆除，炸弹会继续进入下一个阶段。否则，炸弹就会爆炸，打印出 `"BOOM!!!"` 并终止。只有当所有阶段都被拆除后，这个炸弹才算被成功拆除。

There are too many bombs for us to deal with, so we are giving each student a bomb to defuse. Your mission, which you have no choice but to accept, is to defuse your bomb before the due date. Good luck, and welcome to the bomb squad!

炸弹的数量太多，我们无法逐一处理，所以我们给每位学生分配了一个炸弹来拆除。你的任务是，在截止日期之前拆除属于你的那个炸弹，而且你别无选择只能接受这项任务。祝你好运，欢迎加入拆弹小队！

## Step 1: Get Your Bomb

## 步骤 1：获取你的 Bomb

You can obtain your bomb by pointing your Web browser at:

你可以将你的 Web 浏览器指向以下地址来获取你的 bomb：

```
http://$Bomblab::SERVER_NAME:$Bomblab::REQUESTD_PORT/
```

This will display a binary bomb request form for you to fill in. Enter your user name and email address and hit the Submit button. The server will build your bomb and return it to your browser in a tar file called `bombk.tar`, where $k$ is the unique number of your bomb.

这会显示一个二进制炸弹申请表单供你填写。输入你的用户名和电子邮件地址，然后点击 Submit 按钮。服务器会构建你的 bomb，并通过一个名为 `bombk.tar` 的 tar 文件将其返回给你的浏览器，其中 $k$ 是你的 bomb 的唯一编号。

Save the `bombk.tar` file to a (protected) directory in which you plan to do your work. Then give the command:

将 `bombk.tar` 文件保存到一个你打算开展实验工作的（受保护的）目录中。然后执行以下命令：

```bash
tar -xvf bombk.tar
```

This will create a directory called `./bombk` with the following files:

这会创建一个名为 `./bombk` 的目录，其中包含以下文件：

- **README:** Identifies the bomb and its owner.
- **bomb:** The executable binary bomb.
- **bomb.c:** Source file with the bomb's main routine and a friendly greeting from Dr. Evil.
- **writeup.{pdf,ps}:** The lab writeup.

- **README:** 标识该 bomb 及其所有者。
- **bomb:** 可执行的二进制炸弹程序。
- **bomb.c:** 包含 bomb 主程序以及来自 Dr. Evil 的友好问候的源文件。
- **writeup.{pdf,ps}:** 实验说明文档。

If for some reason you request multiple bombs, this is not a problem. Choose one bomb to work on and delete the rest.

如果由于某些原因你申请了多个 bombs，这不是问题。选择其中一个 bomb 进行实验，把其余的删除即可。

## Step 2: Defuse Your Bomb

## 步骤 2：拆除你的 Bomb

Your job for this lab is to defuse your bomb.

你在本次实验中的任务就是拆除你的 bomb。

You must do the assignment on one of the class machines. In fact, there is a rumor that Dr. Evil really is evil, and the bomb will always blow up if run elsewhere. There are several other tamper-proofing devices built into the bomb as well, or so we hear.

你必须在课程提供的某台机器上完成这项作业。实际上，有传言说 Dr. Evil 真的很邪恶，如果在别的地方运行，这个 bomb 总会爆炸。而且据说 bomb 中还内置了其他一些防篡改装置。

You can use many tools to help you defuse your bomb. Please look at the hints section for some tips and ideas. The best way is to use your favorite debugger to step through the disassembled binary.

你可以使用许多工具来帮助你拆除你的 bomb。请查看后面的提示部分，那里有一些建议和思路。最好的方法是使用你最喜欢的调试器，逐步跟踪反汇编后的二进制程序。

Each time your bomb explodes it notifies the bomblab server, and you lose $1/2$ point (up to a max of 20 points) in the final score for the lab. So there are consequences to exploding the bomb. You must be careful!

每次你的 bomb 爆炸时，它都会通知 bomblab server，你的实验最终成绩会被扣掉 $1/2$ 分（最多扣 20 分）。所以让 bomb 爆炸是有代价的。你必须小心！

The first four phases are worth 10 points each. Phases 5 and 6 are a little more difficult, so they are worth 15 points each. So the maximum score you can get is 70 points.

前四个阶段每个值 10 分。第 5 和第 6 阶段稍微更难一些，因此每个值 15 分。所以你能获得的最高分是 70 分。

Although phases get progressively harder to defuse, the expertise you gain as you move from phase to phase should offset this difficulty. However, the last phase will challenge even the best students, so please don't wait until the last minute to start.

虽然随着阶段推进，拆除难度会越来越高，但你在逐步完成各个阶段时积累的经验应该能够抵消这部分难度。不过，最后一个阶段甚至会挑战最优秀的学生，所以请不要拖到最后一刻才开始。

The bomb ignores blank input lines. If you run your bomb with a command line argument, for example,

bomb 会忽略空白输入行。如果你在运行 bomb 时带上一个命令行参数，例如：

```bash
linux> ./bomb psol.txt
```

then it will read the input lines from `psol.txt` until it reaches EOF (end of file), and then switch over to stdin. In a moment of weakness, Dr. Evil added this feature so you don't have to keep retyping the solutions to phases you have already defused.

那么它会从 `psol.txt` 中读取输入行，直到遇到 EOF（end of file，文件结束），然后再切换回 stdin。Dr. Evil 一时心软加入了这个功能，这样你就不必反复重新输入那些已经拆除阶段的答案。

To avoid accidentally detonating the bomb, you will need to learn how to single-step through the assembly code and how to set breakpoints. You will also need to learn how to inspect both the registers and the memory states. One of the nice side-effects of doing the lab is that you will get very good at using a debugger. This is a crucial skill that will pay big dividends the rest of your career.

为了避免意外引爆 bomb，你需要学会如何对汇编代码进行单步执行，以及如何设置断点。你还需要学会如何检查寄存器和内存状态。完成这个实验的一个额外好处是，你会变得非常擅长使用调试器。这是一项关键技能，在你今后的整个职业生涯中都会带来很大的回报。

## Logistics

## 说明

This is an individual project. All handins are electronic. Clarifications and corrections will be posted on the course message board.

这是一个个人项目。所有提交都通过电子方式完成。相关澄清和更正会发布在课程留言板上。

## Handin

## 提交方式

There is no explicit handin. The bomb will notify your instructor automatically about your progress as you work on it. You can keep track of how you are doing by looking at the class scoreboard at:

没有显式的提交步骤。当你进行实验时，bomb 会自动将你的进度通知给授课教师。你可以通过查看课程记分板来跟踪自己的完成情况：

```
http://$Bomblab::SERVER_NAME:$Bomblab::REQUESTD_PORT/scoreboard
```

This web page is updated continuously to show the progress for each bomb.

这个网页会持续更新，以显示每个 bomb 的进度。

## Hints (Please read this!)

## 提示（请务必阅读！）

There are many ways of defusing your bomb. You can examine it in great detail without ever running the program, and figure out exactly what it does. This is a useful technique, but it not always easy to do. You can also run it under a debugger, watch what it does step by step, and use this information to defuse it. This is probably the fastest way of defusing it.

拆除你的 bomb 有很多种方法。你可以在完全不运行程序的情况下，对它进行非常细致的检查，并准确搞清楚它的行为。这是一种很有用的技术，但做起来并不总是容易。你也可以在调试器下运行它，逐步观察它的行为，并利用这些信息来拆除它。这大概是最快的拆除方式。

We do make one request, please do not use brute force! You could write a program that will try every possible key to find the right one. But this is no good for several reasons:

我们确实有一个要求：请不要使用暴力破解（brute force）！你当然可以写一个程序，尝试所有可能的 key 来找到正确答案。但这样做有几个明显的问题：

- You lose $1/2$ point (up to a max of 20 points) every time you guess incorrectly and the bomb explodes.
- Every time you guess wrong, a message is sent to the bomblab server. You could very quickly saturate the network with these messages, and cause the system administrators to revoke your computer access.
- We haven't told you how long the strings are, nor have we told you what characters are in them. Even if you made the (incorrect) assumptions that they all are less than 80 characters long and only contain letters, then you will have $26^{80}$ guesses for each phase. This will take a very long time to run, and you will not get the answer before the assignment is due.

- 每次你猜错并导致 bomb 爆炸时，你都会损失 $1/2$ 分（最多扣 20 分）。
- 每次你猜错时，都会有一条消息被发送到 bomblab server。你很快就可能用这些消息把网络占满，并导致系统管理员撤销你的计算机使用权限。
- 我们没有告诉你这些字符串有多长，也没有告诉你它们包含哪些字符。即使你作出一种错误的假设，认为它们都短于 80 个字符并且只包含字母，那么每个阶段你仍然需要尝试 $26^{80}$ 种可能。这会运行极其漫长的时间，而你根本不可能在作业截止前得到答案。

There are many tools which are designed to help you figure out both how programs work, and what is wrong when they don't work. Here is a list of some of the tools you may find useful in analyzing your bomb, and hints on how to use them.

有很多工具专门用来帮助你理解程序是如何工作的，以及在程序出问题时究竟哪里出了问题。下面列出了一些在分析你的 bomb 时可能有用的工具，以及它们的使用提示。

### gdb

### gdb

The GNU debugger, this is a command line debugger tool available on virtually every platform. You can trace through a program line by line, examine memory and registers, look at both the source code and assembly code (we are not giving you the source code for most of your bomb), set breakpoints, set memory watch points, and write scripts.

GNU 调试器（GNU debugger）是一种几乎在所有平台上都可用的命令行调试工具。你可以逐行跟踪程序，检查内存和寄存器，查看源代码和汇编代码（你的 bomb 大部分代码并不会向你提供源代码），设置断点，设置内存监视点，以及编写脚本。

The CS:APP web site:

CS:APP 网站：

```
http://csapp.cs.cmu.edu/public/students.html
```

has a very handy single-page gdb summary that you can print out and use as a reference. Here are some other tips for using gdb.

其中有一份非常实用的单页 gdb 摘要，你可以打印出来作为参考。下面还有一些使用 gdb 的提示。

- To keep the bomb from blowing up every time you type in a wrong input, you'll want to learn how to set breakpoints.
- For online documentation, type `help` at the gdb command prompt, or type `man gdb`, or `info gdb` at a Unix prompt. Some people also like to run gdb under gdb-mode in emacs.

- 为了避免每次输入错误时 bomb 都爆炸，你会需要学会如何设置断点。
- 如果要查看在线文档，可以在 gdb 命令提示符中输入 `help`，或者在 Unix 提示符下输入 `man gdb` 或 `info gdb`。有些人也喜欢在 emacs 的 gdb-mode 下运行 gdb。

### objdump -t

### objdump -t

This will print out the bomb's symbol table. The symbol table includes the names of all functions and global variables in the bomb, the names of all the functions the bomb calls, and their addresses. You may learn something by looking at the function names!

这个工具会打印出 bomb 的符号表。符号表包含 bomb 中所有函数和全局变量的名称、bomb 调用的所有函数名称，以及它们的地址。仅仅看看函数名，你可能就能发现一些线索！

### objdump -d

### objdump -d

Use this to disassemble all of the code in the bomb. You can also just look at individual functions. Reading the assembler code can tell you how the bomb works.

用它可以反汇编 bomb 中的全部代码。你也可以只查看单个函数。阅读汇编代码可以帮助你理解 bomb 是如何工作的。

Although `objdump -d` gives you a lot of information, it doesn't tell you the whole story. Calls to system-level functions are displayed in a cryptic form. For example, a call to `sscanf` might appear as:

虽然 `objdump -d` 会提供大量信息，但它并不会告诉你全部情况。对系统级函数的调用会以一种不太直观的形式显示。例如，对 `sscanf` 的调用可能看起来像这样：

```
8048c36: e8 99 fc ff ff call 80488d4 <_init+0x1a0>
```

To determine that the call was to `sscanf`, you would need to disassemble within `sscanf`.

要确定这个调用实际上是对 `sscanf` 的调用，你还需要进入 `sscanf` 内部继续反汇编。

### strings

### strings

This utility will display the printable strings in your bomb.

这个工具会显示你的 bomb 中所有可打印的字符串。

---

---

Looking for a particular tool? How about documentation? Don't forget, the commands `apropos`, `man`, and `info` are your friends. In particular, `man ascii` might come in useful. `info gas` will give you more than you ever wanted to know about the GNU Assembler. Also, the web may also be a treasure trove of information. If you get stumped, feel free to ask your instructor for help.

在找某个特定工具吗？或者在找文档吗？别忘了，`apropos`、`man` 和 `info` 这些命令都会是你的好帮手。尤其是，`man ascii` 可能会派上用场。`info gas` 会告诉你关于 GNU Assembler 的大量信息，甚至多到超出你的需要。另外，Web 上也可能是一个信息宝库。如果你卡住了，随时可以向授课教师寻求帮助。
