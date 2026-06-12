# Lab Assignment L2:             Defusing a Binary Bomb

15-213 Fall 20xx  
Assigned: Sept. 13, Due: Friday Sept. 22

Harry Bovik (bovik@cs.cmu.edu) is the lead person for this lab.

### 1 Introduction

The nefarious Dr. Evil has planted a slew of "binary bombs" on our class machines. A binary bomb is a program that consists of a sequence of phases. Each phase expects you to type a particular string on stdin. If you type the correct string, then the phase is defused and the bomb proceeds to the next phase. Otherwise, the bomb explodes by printing "BOOM!!!" and then terminating. The bomb is defused when every phase has been defused.

There are too many bombs for us to deal with, so we are giving each student a bomb to defuse. Your mission, which you have no choice but to accept, is to defuse your bomb before the due date. Good luck, and welcome to the bomb squad!

### Step 1: Get Your Bomb

You can obtain your bomb by pointing your Web browser at:

http://$Bomblab::SERVER_NAME:$Bomblab::REQUESTD_PORT/

This will display a binary bomb request form for you to fill in. Enter your user name and email address and hit the Submit button. The server will build your bomb and return it to your browser in a tar file called bombk.tar, where k is the unique number of your bomb.

Save the bombk.tar file to a (protected) directory in which you plan to do your work. Then give the command: tar -xvf bombk.tar. This will create a directory called ./bombk with the following files:

- README: Identifies the bomb and its owners.

- bomb: The executable binary bomb.

- bomb.c: Source file with the bomb's main routine and a friendly greeting from Dr. Evil.

- writeup. {pdf,ps }: The lab writeup.

If for some reason you request multiple bombs, this is not a problem. Choose one bomb to work on and delete the rest.

### Step 2: Defuse Your Bomb

Your job for this lab is to defuse your bomb.

You must do the assignment on one of the class machines. In fact, there is a rumor that Dr. Evil really is evil, and the bomb will always blow up if run elsewhere. There are several other tamper-proofing devices built into the bomb as well, or so we hear.

You can use many tools to help you defuse your bomb. Please look at the hints section for some tips and ideas. The best way is to use your favorite debugger to step through the disassembled binary.

Each time your bomb explodes it notifies the bomblab server, and you lose 1/2 point (up to a max of 20 points) in the final score for the lab. So there are consequences to exploding the bomb. You must be careful!

The first four phases are worth 10 points each. Phases 5 and 6 are a little more difficult, so they are worth 15 points each. So the maximum score you can get is 70 points.

Although phases get progressively harder to defuse, the expertise you gain as you move from phase to phase should offset this difficulty. However, the last phase will challenge even the best students, so please don't wait until the last minute to start.

The bomb ignores blank input lines. If you run your bomb with a command line argument, for example,

linux> ./bomb psol.txt

then it will read the input lines from psol.txt until it reaches EOF (end of file), and then switch over to stdin. In a moment of weakness, Dr. Evil added this feature so you don't have to keep retyping the solutions to phases you have already defused.

To avoid accidentally detonating the bomb, you will need to learn how to single-step through the assembly code and how to set breakpoints. You will also need to learn how to inspect both the registers and the memory states. One of the nice side-effects of doing the lab is that you will get very good at using a debugger. This is a crucial skill that will pay big dividends the rest of your career.

### Logistics

This is an individual project. All handins are electronic. Clarifications and corrections will be posted on the course message board.

### Handin

There is no explicit handin. The bomb will notify your instructor automatically about your progress as you work on it. You can keep track of how you are doing by looking at the class scoreboard at:

http://$Bomblab::SERVER_NAME:$Bomblab::REQUESTD_PORT/scoreboard

This web page is updated continuously to show the progress for each bomb.

### Hints (Please read this!)

There are many ways of defusing your bomb. You can examine it in great detail without ever running the program, and figure out exactly what it does. This is a useful technique, but it not always easy to do. You can also run it under a debugger, watch what it does step by step, and use this information to defuse it. This is probably the fastest way of defusing it.

We do make one request, please do not use brute force! You could write a program that will try every possible key to find the right one. But this is no good for several reasons:

- You lose 1/2 point (up to a max of 20 points) every time you guess incorrectly and the bomb explodes.

- Every time you guess wrong, a message is sent to the bomblab server. You could very quickly saturate the network with these messages, and cause the system administrators to revoke your computer access.

- We haven't told you how long the strings are, nor have we told you what characters are in them. Even if you made the (incorrect) assumptions that they all are less than 80 characters long and only contain letters, then you will have 2680 guesses for each phase. This will take a very long time to run, and you will not get the answer before the assignment is due.

There are many tools which are designed to help you figure out both how programs work, and what is wrong when they don't work. Here is a list of some of the tools you may find useful in analyzing your bomb, and hints on how to use them.

- gdb

The GNU debugger, this is a command line debugger tool available on virtually every platform. You can trace through a program line by line, examine memory and registers, look at both the source code and assembly code (we are not giving you the source code for most of your bomb), set breakpoints, set memory watch points, and write scripts.

The CS:APP web site

http://csapp.cs.cmu.edu/public/students.html

has a very handy single-page gdb summary that you can print out and use as a reference. Here are some other tips for using gdb.

  - To keep the bomb from blowing up every time you type in a wrong input, you'll want to learn how to set breakpoints.

  - For online documentation, type "help " at the gdb command prompt, or type "man gdb ", or "info gdb " at a Unix prompt. Some people also like to run gdb under gdb-mode in emacs.

- objdump -t

This will print out the bomb's symbol table. The symbol table includes the names of all functions and global variables in the bomb, the names of all the functions the bomb calls, and their addresses. You may learn something by looking at the function names!

- objdump -d

Use this to disassemble all of the code in the bomb. You can also just look at individual functions. Reading the assembler code can tell you how the bomb works.

Although objdump -d gives you a lot of information, it doesn't tell you the whole story. Calls to system-level functions are displayed in a cryptic form. For example, a call to sscanf might appear as:

8048c36: e8 99 fc ff ff call 80488d4 <_init+0x1a0>

To determine that the call was to sscanf, you would need to disassemble within gdb.

- strings

This utility will display the printable strings in your bomb.

Looking for a particular tool? How about documentation? Don't forget, the commands apropos, man, and info are your friends. In particular, man ascii might come in useful. info gas will give you more than you ever wanted to know about the GNU Assembler. Also, the web may also be a treasure trove of information. If you get stumped, feel free to ask your instructor for help.

---

# 中文译文

# Lab Assignment L2：拆除二进制炸弹

15-213 20xx 年秋季  
布置时间：9 月 13 日，截止时间：9 月 22 日（周五）

Harry Bovik (bovik@cs.cmu.edu) 是本次实验的负责人。

### 1 引言

邪恶的 Dr. Evil 在我们的课程机器上放置了一批“binary bombs（二进制炸弹）”。所谓二进制炸弹，是一个由若干阶段组成的程序。每个阶段都要求你在 `stdin` 中输入一个特定字符串。如果你输入正确，该阶段就会被解除，炸弹会继续进入下一个阶段；否则，炸弹会打印 `"BOOM!!!"` 并立即终止。只有当所有阶段都被成功解除后，炸弹才算被完全拆除。

因为炸弹太多，我们处理不过来，所以每位同学都会被分配一个炸弹来拆除。你的任务是，在截止日期前把自己的炸弹拆掉，而且你别无选择只能接受。祝你好运，欢迎加入拆弹小队！

### 第一步：获取你的炸弹

你可以在浏览器中访问下面这个地址来获取自己的炸弹：

`http://$Bomblab::SERVER_NAME:$Bomblab::REQUESTD_PORT/`

页面会显示一个二进制炸弹申请表。输入你的用户名和邮箱地址，然后点击 `Submit`。服务器会构建属于你的炸弹，并以一个名为 `bombk.tar` 的 `tar` 文件返回给浏览器，其中 `k` 是你的炸弹的唯一编号。

把 `bombk.tar` 保存到一个受保护目录中，并准备在该目录里完成实验。然后执行命令 `tar -xvf bombk.tar`。这会创建一个名为 `./bombk` 的目录，其中包含如下文件：

- `README`：标识该炸弹及其所有者。
- `bomb`：可执行的二进制炸弹程序。
- `bomb.c`：包含炸弹主程序以及来自 Dr. Evil 友好问候的源文件。
- `writeup.{pdf,ps}`：实验说明文档。

如果你因为某些原因申请了多个炸弹，也没关系。选定其中一个来完成实验，其余的删除即可。

### 第二步：拆除你的炸弹

本实验的任务就是拆除你的炸弹。

你必须在课程指定的机器上完成这项作业。据说 Dr. Evil 真的很邪恶，如果在别的地方运行，炸弹总会爆炸。除此之外，炸弹内部似乎还加了其他一些防篡改机制。

你可以使用很多工具帮助自己拆弹。请阅读后面的提示部分获取一些建议。最好的方法通常是使用你喜欢的 debugger（调试器）逐步跟踪反汇编后的二进制代码。

每次炸弹爆炸，它都会通知 `bomblab` 服务器，而你的实验成绩会被扣掉 `1/2` 分（最多扣 20 分）。所以让炸弹爆炸是有代价的，你必须非常小心。

前四个阶段每个值 10 分。第 5 和第 6 阶段更难一些，所以各值 15 分。因此实验总分为 70 分。

虽然阶段会越来越难，但你在不断推进过程中积累的经验也会帮助你抵消这部分难度。不过最后一个阶段即便对最优秀的同学来说也是挑战，所以请不要拖到最后才开始。

炸弹会忽略空白输入行。如果你在命令行中给炸弹传入一个文件参数，例如：

`linux> ./bomb psol.txt`

那么它会先从 `psol.txt` 中读取输入，直到遇到 `EOF`，然后再切回 `stdin`。Dr. Evil 一时心软加上了这个功能，这样你就不必反复重新输入已经拆除阶段的答案了。

为了避免误触引爆炸弹，你需要学会如何单步执行汇编代码、如何设置断点，以及如何检查寄存器和内存状态。这个实验的一个副产品是：你会变得非常擅长使用调试器。这是一项关键技能，会在你之后的学习和工作中持续带来回报。

### 安排

这是一个个人项目。所有提交均为电子提交。相关澄清和修正都会发布在课程留言板上。

### 提交

本实验没有显式的 handin（提交）步骤。你在拆弹过程中的进度会由炸弹自动通知给教师。你可以通过查看课程 scoreboard 来跟踪自己的表现：

`http://$Bomblab::SERVER_NAME:$Bomblab::REQUESTD_PORT/scoreboard`

这个网页会持续更新，以显示每个炸弹当前的处理进度。

### 提示（请务必阅读）

拆除炸弹的方法有很多。你可以完全不运行程序，而是通过细致分析推导出它到底做了什么。这是一种有用的方法，但并不总是容易。你也可以在 debugger 下运行程序，逐步观察其行为，并利用这些信息来拆弹。这通常是最快的方法。

不过我们有一个明确要求：不要使用 brute force（暴力穷举）。虽然你可以写程序枚举所有可能输入，但这并不可取，原因有以下几点：

- 每次猜错并导致炸弹爆炸，你都会损失 `1/2` 分（最多扣 20 分）。
- 每次猜错都会向 `bomblab` 服务器发送消息。你很可能会迅速把网络打满，甚至让系统管理员撤销你的机器使用权限。
- 我们没有告诉你字符串长度，也没有告诉你字符集合。即使你错误地假设它们都少于 80 个字符且只包含字母，每个阶段仍然会有 `26^80` 种可能，这几乎不可能在截止前穷举完成。

有很多工具可以帮助你理解程序是如何工作的，以及当程序出问题时问题出在哪里。下面列出了一些你在分析炸弹时可能会用到的工具：

- `gdb`：GNU 调试器，几乎所有平台上都可用。你可以逐行跟踪程序、检查内存和寄存器、查看源代码和汇编代码（不过大多数炸弹不会给你源代码）、设置断点和观察点、编写脚本等。

CS:APP 网站 `http://csapp.cs.cmu.edu/public/students.html` 上提供了一份非常方便的单页 `gdb` 速查表，你可以打印出来使用。额外建议如下：

  - 为了避免每次输错都引爆炸弹，你应该学会如何设置断点。
  - 查看文档时，可以在 `gdb` 提示符下输入 `"help"`，或在 Unix 提示符下输入 `"man gdb"` / `"info gdb"`。有些同学也喜欢在 `emacs` 的 `gdb-mode` 中运行 `gdb`。

- `objdump -t`：打印炸弹的 symbol table（符号表），其中包含函数名、全局变量名、被调用函数及其地址。只看函数名你就可能得到不少线索。

- `objdump -d`：对炸弹的代码进行反汇编，也可以只看某些函数。阅读汇编代码能帮助你理解炸弹的工作方式。

不过 `objdump -d` 虽然信息很多，却不会告诉你全部。例如，对系统级函数的调用常常会以晦涩形式显示。比如一个 `sscanf` 调用可能会显示为：

`8048c36: e8 99 fc ff ff call 80488d4 <_init+0x1a0>`

如果你想确认它其实调用的是 `sscanf`，就需要在 `gdb` 中进一步反汇编。

- `strings`：这个工具会显示炸弹中所有可打印字符串。

如果你需要查找某个特定工具或相关文档，别忘了 `apropos`、`man` 和 `info` 这些命令。特别是 `man ascii` 可能会很有用，`info gas` 会告诉你关于 GNU Assembler 的海量信息。除此之外，Web 上也常常是很好的信息来源。如果你实在卡住了，也可以向教师求助。
