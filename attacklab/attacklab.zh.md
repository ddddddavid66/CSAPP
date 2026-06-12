# The Attack Lab：理解缓冲区溢出漏洞

15-213，20xx 年秋季  
布置时间：9 月 29 日（周二）

## 1 引言

这次作业要求你针对两个包含不同安全漏洞的程序，总共构造五种攻击。通过本实验，你将获得以下收获：

- 学习当程序没有对 buffer overflow（缓冲区溢出）做好防护时，攻击者可以如何利用这些安全漏洞。

- 进一步理解如何编写更安全的程序，以及编译器和操作系统为降低程序脆弱性所提供的一些机制。

- 更深入地理解 x86-64 机器代码中的栈和参数传递机制。

- 更深入地理解 x86-64 指令的编码方式。

- 积累更多使用 `GDB`、`OBJDUMP` 等调试工具的经验。

注意：在本实验中，你会亲自接触一些用来利用操作系统和网络服务器安全弱点的方法。我们的目的是帮助你理解程序运行时的行为，以及这些安全缺陷的本质，从而在你编写系统代码时主动避免这些问题。我们绝不鼓励你使用其他任何形式的攻击去非法获取系统资源。

你会希望把 CS:APP3e 书中的 3.10.3 和 3.10.4 节作为本实验的重要参考材料来学习。

## 2 安排

和往常一样，这是一个个人项目。你需要为系统为你定制生成的目标程序构造攻击。

### 2.1 获取文件

你可以在浏览器中访问以下地址来获取实验文件：

```text
http://$Attacklab::SERVER_NAME:15513/
```

教师说明：`$Attacklab::SERVER_NAME` 是运行 attacklab 服务器的机器名。你需要在 `attacklab/Attacklab.pm` 和 `attacklab/src/build/driverhdrs.h` 中定义它。

服务器会构建你的目标文件，并把它们打包成名为 `targetk.tar` 的 `tar` 文件返回给浏览器，其中 `k` 是你的目标程序的唯一编号。

注意：构建并下载你的 target 需要几秒钟，请耐心等待。

把 `targetk.tar` 保存到一个（受保护的）Linux 目录中，并在该目录里完成实验。然后执行命令：`tar -xvf targetk.tar`。这会解压出一个名为 `targetk` 的目录，其中包含下面描述的文件。

你只应该下载一套文件。如果因为某些原因下载了多个 target，请选定一个进行实验，其他的全部删除。

警告：如果你在 PC 上用 `Winzip` 之类的工具，或者直接让浏览器帮你解压 `targetk.tar`，你很可能会把可执行文件上的 permission bits（权限位）重置掉。

`targetk` 目录中的文件包括：

- `README.txt`：描述目录内容的文件。

- `ctarget`：一个容易受到 code-injection（代码注入）攻击的可执行程序。

- `rtarget`：一个容易受到 return-oriented programming（ROP）攻击的可执行程序。

- `cookie.txt`：一个 8 位十六进制数，你会在攻击中把它当作自己的唯一标识符使用。

- `farm.c`：你的 target 的 “gadget farm” 源代码，你会在构造 ROP 攻击时使用它。

- `hex2raw`：一个用来生成攻击字符串的工具。

在下面的说明中，我们默认你已经把这些文件复制到了一个受保护的本地目录中，并且你是在该本地目录中执行这些程序。

### 2.2 重要说明

下面总结了本实验中与“有效解答”有关的一些重要规则。第一次阅读本文档时，这些内容可能不太好理解。把它们集中列在这里，是为了让你在真正开始动手后有一个统一的规则参考。

- 你必须在与生成 target 的机器相似的环境中完成这项作业。

- 你的解答不能通过攻击去绕过程序中的验证代码。更具体地说，你在攻击字符串中加入、并供 `ret` 指令使用的任意地址，必须指向以下几类位置之一：

  - 函数 `touch1`、`touch2` 或 `touch3` 的地址。

  - 你自己注入代码的地址。

  - 你的 gadget farm 中某个 gadget 的地址。

- 你只能从 `rtarget` 文件中、并且地址位于 `start_farm` 与 `end_farm` 之间的区域构造 gadgets。

## 3 目标程序

`CTARGET` 和 `RTARGET` 都会从标准输入读取字符串。它们都是通过下面这个 `getbuf` 函数来完成读取的：

```c
unsigned   getbuf()
{
       char  buf[BUFFER_SIZE];
       Gets(buf);
       return   1;
}
```

`Gets` 函数与标准库函数 `gets` 很相似：它从标准输入读取一个字符串（以 `'\n'` 或文件结束为终止），并把它连同空字符结尾一起写入指定目标中。在这段代码里，目标是数组 `buf`，它被声明为 `BUFFER_SIZE` 字节长。在你的 targets 生成时，`BUFFER_SIZE` 被设定成了只对你这个程序版本有效的编译期常量。

`Gets()` 和 `gets()` 都没有办法判断目标缓冲区是否足够容纳它们所读取的字符串。它们只是简单地复制一串字节，因此可能会越过目标位置已经分配好的边界。

如果用户输入并被 `getbuf` 读取的字符串足够短，那么 `getbuf` 显然会像下面的执行示例所示那样返回 `1`：

```text
unix> ./ctarget
```

`Cookie: 0x1a7dd803 Type string: Keep it short! No exploit. Getbuf returned 0x1 Normal return`

而如果你输入一个较长的字符串，通常就会出现错误：

```text
unix> ./ctarget
Cookie: 0x1a7dd803
Type string: This is not a very interesting string, but it has the property ...
Ouch!: You caused a segmentation fault!
Better luck next time
```

（注意，这里显示的 `cookie` 数值与你自己的会不同。）程序 `RTARGET` 也会表现出相同的行为。正如错误信息所表明的那样，缓冲区越界通常会破坏程序状态，从而导致内存访问错误。你的任务就是更聪明地构造输入给 `CTARGET` 和 `RTARGET` 的字符串，让它们做出更有意思的事情。这些字符串被称为 exploit strings（利用字符串）。

`CTARGET` 和 `RTARGET` 都支持几个不同的命令行参数：

### -h：打印所有可能的命令行参数

### -q：不要把结果发送到评分服务器

### -i FILE：从文件读取输入，而不是从标准输入读取

你的 exploit strings 往往会包含一些并不对应可打印 ASCII 字符的字节值。程序 `HEX2RAW` 可以帮助你生成这种原始字符串。关于如何使用 `HEX2RAW`，请参考附录 A。

### 重要说明：

- 你的 exploit string 不能在中间任何位置包含字节值 `0x0a`，因为它是换行符 `'\n'` 的 ASCII 编码。当 `Gets` 遇到这个字节时，它会认为你打算在这里终止字符串。

- `HEX2RAW` 期望输入的是由一个或多个空白字符分隔开的两位十六进制值。因此，如果你想构造十六进制值为 `0` 的字节，就必须把它写成 `00`。如果你想构造单词 `0xdeadbeef`，则应该向 `HEX2RAW` 传入 `"ef be ad de "`（注意 little-endian 字节序要求反向书写）。

当你正确完成某一个 level 时，你的目标程序会自动向评分服务器发送通知。例如：

```text
unix> ./hex2raw < ctarget.l2.txt | ./ctarget
Cookie: 0x1a7dd803
Type string:Touch2!: You called touch2(0x1a7dd803)
Valid solution for level 2 with target ctarget
PASSED: Sent exploit string to server to be validated.
NICE JOB!
```

`Figure 1` 总结了本实验的五个阶段：

- 第 1 阶段：`CTARGET`，Level 1，`CI`，`touch1`，10 分
- 第 2 阶段：`CTARGET`，Level 2，`CI`，`touch2`，25 分
- 第 3 阶段：`CTARGET`，Level 3，`CI`，`touch3`，25 分
- 第 4 阶段：`RTARGET`，Level 2，`ROP`，`touch2`，35 分
- 第 5 阶段：`RTARGET`，Level 3，`ROP`，`touch3`，5 分

其中，`CI` 表示 Code Injection，`ROP` 表示 Return-Oriented Programming。

*图 1：Attack Lab 各阶段概览*

服务器会测试你的 exploit string，以确保它确实有效，并更新 Attacklab 的 scoreboard 页面，显示你的用户 ID（为了匿名，会以 target 编号来表示）已经完成了这个阶段。

你可以在浏览器中访问以下地址查看 scoreboard：

```text
http://$Attacklab::SERVER_NAME:15513/scoreboard
```

与 Bomb Lab 不同，本实验中犯错不会被扣分。所以你可以放心大胆地向 `CTARGET` 和 `RTARGET` 尝试各种字符串。

重要说明：你可以在任意 Linux 机器上研究和调试你的解法，但如果要正式提交解答，你必须运行在以下机器之一：

教师说明：请在这里插入你在 `buflab/src/config.c` 中配置为合法域名的机器列表。

*图 1 总结了实验的五个阶段。可以看出，前三个阶段是针对 `CTARGET` 的 code-injection（CI）攻击，而后两个阶段则是针对 `RTARGET` 的 return-oriented-programming（ROP）攻击。*

## 4 第一部分：代码注入攻击

在前三个阶段中，你的 exploit strings 将会攻击 `CTARGET`。这个程序被设置成：栈中的位置在多次运行之间保持一致，并且栈上的数据可以被当作可执行代码。这两个特性让它很容易受到 exploit strings 中直接携带机器码的攻击。

### 4.1 Level 1

在第 1 阶段中，你不需要注入新代码。相反，你的 exploit string 要把程序重定向到一个已经存在的过程上执行。

函数 `getbuf` 是由 `CTARGET` 中一个名为 `test` 的函数调用的，后者的 C 代码如下：

```text
void  test()
{

       int  val;
       val  =  getbuf();
       printf("No    exploit.
                                 Getbuf   returned   0x%x\n",    val);
}
```

当 `getbuf` 执行它的 `return` 语句时（也就是 `getbuf` 的第 5 行），程序通常会恢复到 `test` 函数中继续执行（对应这个函数的第 5 行）。我们希望改变这种行为。在文件 `ctarget` 中，存在一个名为 `touch1` 的函数，其 C 形式如下：

```c
void  touch1()
{
       vlevel   = 1;
                              /* Part   of validation    protocol   */

       printf("Touch1!:     You  called   touch1()\n");
       validate(1);
       exit(0);
}
```

你的任务是让 `CTARGET` 在 `getbuf` 执行返回时转而去执行 `touch1` 的代码，而不是返回到 `test`。注意，你的 exploit string 可能会破坏栈上与本阶段无直接关系的其他部分，但这不会成为问题，因为 `touch1` 会直接让程序退出。

### 一些建议：

- 为这个 level 设计 exploit string 所需的全部信息，都可以通过检查 `CTARGET` 的反汇编版本得到。请使用 `objdump -d` 生成这份反汇编。

- 核心思路是：把 `touch1` 起始地址的字节表示放到合适的位置，使得 `getbuf` 末尾的 `ret` 指令会把控制权转移到 `touch1`。

- 注意字节序。

- 你可能会希望使用 `GDB` 单步跟踪 `getbuf` 最后的几条指令，以确认程序行为是否符合预期。

- `buf` 在 `getbuf` 栈帧中的位置取决于编译期常量 `BUFFER_SIZE` 的数值，也取决于 `GCC` 所采用的栈空间分配策略。你需要通过反汇编代码来判断它的实际位置。

### 4.2 Level 2

第 2 阶段要求你把一小段代码作为 exploit string 的组成部分注入进去。

在文件 `ctarget` 中，有一个名为 `touch2` 的函数，其 C 形式如下：

```text
void  touch2(unsigned     val)
```

```c
{
       vlevel   = 2;
                              /* Part   of validation    protocol   */

       if  (val  ==  cookie)   {
            printf("Touch2!:     You  called   touch2(0x%.8x)\n",      val);
            validate(2);
       }  else  {
            printf("Misfire:     You  called   touch2(0x%.8x)\n",      val);
            fail(2);

        }
        exit(0);
}
```

你的任务是让 `CTARGET` 在返回时转去执行 `touch2`，而不是返回到 `test`。不过这一次，你还必须让 `touch2` 认为你把自己的 `cookie` 当作它的参数传了进去。

### 一些建议：

- 你需要把“你注入代码的地址”的字节表示放在合适的位置，使得 `getbuf` 末尾的 `ret` 会跳转到你的代码。

- 请回忆：函数的第一个参数是通过寄存器 `%rdi` 传递的。

- 你的注入代码应当先把 `%rdi` 设置成你的 `cookie`，然后通过一个 `ret` 指令把控制权转移到 `touch2` 的第一条指令。

- 不要试图在 exploit code 中使用 `jmp` 或 `call` 指令。这些指令的目标地址编码不容易正确构造。无论是否真的在“函数返回”，你都应该统一使用 `ret` 指令来做控制流跳转。

- 关于如何使用工具生成指令序列的字节级表示，请参阅附录 B。

### 4.3 Level 3

第 3 阶段同样是代码注入攻击，但这一次你要传递的是一个字符串参数。

在文件 `ctarget` 中，函数 `hexmatch` 和 `touch3` 的 C 形式如下：

```c
/*  Compare   string   to hex  represention     of unsigned    value  */
int  hexmatch(unsigned      val,  char  *sval)
{
       char  cbuf[110];

       /*  Make  position   of  check   string  unpredictable     */
       char  *s  =  cbuf  + random()    % 100;
       sprintf(s,    "%.8x",   val);
       return   strncmp(sval,    s,  9)  ==  0;
}
```

```c
void  touch3(char    *sval)

{
        vlevel   = 3;
                               /* Part   of validation    protocol   */
        if  (hexmatch(cookie,     sval))   {
             printf("Touch3!:     You  called   touch3(\"%s\")\n",      sval);
             validate(3);
        }  else  {

             printf("Misfire:     You  called   touch3(\"%s\")\n",      sval);
             fail(3);
        }
        exit(0);
}
```

你的任务是让 `CTARGET` 在返回时去执行 `touch3`，而不是回到 `test`。你必须让 `touch3` 认为你传给它的是自己 `cookie` 的字符串表示形式。

### 一些建议：

- 你需要把 `cookie` 的字符串形式放进 exploit string 中。这个字符串应该由 8 个十六进制数字组成，顺序从高位到低位，并且前面不能带 `"0x"`。

- 请回忆：在 C 语言中，字符串表示为一串字节，最后跟着一个值为 `0` 的字节。你可以在任意 Linux 机器上输入 `man ascii`，查看你需要的字符对应的字节表示。

- 你的注入代码应当把寄存器 `%rdi` 设置成这个字符串的地址。

- 当调用 `hexmatch` 和 `strncmp` 时，它们会向栈中压入数据，从而覆盖原来 `getbuf` 的缓冲区所占用的一部分内存。因此，你必须非常仔细地决定 `cookie` 字符串放在 exploit string 的什么位置。

## 5 第二部分：返回导向编程

针对 `RTARGET` 执行 code-injection 攻击，要比攻击 `CTARGET` 困难得多，因为它使用了两种反制技术：

- 它使用了随机化，使得栈中的位置在不同运行之间不相同。这就让你无法确定自己注入的代码究竟会落在什么位置。

- 它把存放栈的那一段内存标记成不可执行，因此即使你真的能把程序计数器设置到你注入代码的开头，程序也会因为 segmentation fault 而失败。

幸运的是，聪明的人们想出了另一种办法：不注入新代码，而是通过执行程序里已经存在的代码片段来完成有用的操作。这种最通用的思路叫做 return-oriented programming（ROP）[1, 2]。ROP 的策略是：在已有程序中找出一段一段的字节序列，这些序列由一条或多条指令组成，并以 `ret` 指令结尾。这样的代码片段就被称为 gadget。

图 2 展示了如何通过栈来组织一串长度为 `n` 的 gadgets 依次执行。栈中保存了一连串 gadget 地址。每个 gadget 都是一段指令字节序列，而最后一个字节是 `0xc3`，也就是 `ret` 指令的编码。当程序从这种栈布局开始执行 `ret` 时，它就会启动一个 gadget 链；每个 gadget 结尾的 `ret` 都会把控制流跳转到下一个 gadget 的开头。

gadget 可以来自编译器为某些 assembly-language statements 生成的代码，特别是函数结尾处的那类代码。实践中，这种形式的 gadget 可能会有一些有用的例子，但通常不足以完成复杂操作。例如，编译后的函数几乎不太可能恰好在 `ret` 前以 `popq %rdi` 结尾。幸运的是，由于 x86-64 是面向字节的指令集，你往往可以从别的指令字节序列中切出一段子序列，把它当作 gadget 使用。

例如，在某个版本的 `rtarget` 中，下面这个 C 函数会生成一段代码：

`void setval_210(unsigned *p) { *p = 3347663060U; }`

这个函数本身看起来几乎不可能对攻击有帮助。但它对应的反汇编代码却包含了一段很有趣的字节序列：

```asm
0000000000400f15     <setval_210>:
  400f15:
                    c7  07 d4  48  89  c7
                                                  movl
                                                           $0xc78948d4,(%rdi)
  400f1b:
                    c3
                                                  retq
```

其中，字节序列 `48 89 c7` 正好编码了指令 `movq %rax, %rdi`。（有用的 `movq` 编码见 Figure 3A。）紧随其后的字节 `c3` 则编码了 `ret`。函数从地址 `0x400f15` 开始，而这段序列从该函数的第 4 个字节开始。因此，这段代码中其实隐藏着一个 gadget，它的起始地址是 `0x400f18`，功能是把寄存器 `%rax` 中的 64 位值复制到 `%rdi`。

你的 `RTARGET` 代码中，在我们称作 gadget farm 的区域里，还有很多与 `setval_210` 类似的函数。你的任务是识别 gadget farm 中有用的 gadgets，并利用它们来完成与 Phase 2、Phase 3 类似的攻击。

重要：在你自己的 `rtarget` 中，gadget farm 的范围由函数 `start_farm` 和 `end_farm` 界定。不要尝试从程序的其他代码区域构造 gadgets。

### 5.1 Level 2

在 Phase 4 中，你需要重复 Phase 2 的攻击目标，但这次要在 `RTARGET` 上，使用 gadget farm 中的 gadgets 来完成。你只能使用以下几类指令构造解答，并且只能使用前八个 x86-64 寄存器（`%rax`–`%rdi`）：

- `movq`：其编码见 Figure 3A。

- `popq`：其编码见 Figure 3B。

- `ret`：该指令由单个字节 `0xc3` 编码。

- `nop`：该指令读作 “no op”，表示 “no operation”，由单个字节 `0x90` 编码。它唯一的效果就是让程序计数器加 1。

### 一些建议：

- 你所需要的所有 gadgets 都可以在 `rtarget` 中 `start_farm` 到 `mid_farm` 之间的代码区域里找到。

- 这个攻击只需要两个 gadgets 就可以完成。

- 当某个 gadget 使用 `popq` 指令时，它会从栈中弹出数据。因此，你的 exploit string 会同时包含 gadget 地址和数据本身。

### 5.2 Level 3

在挑战 Phase 5 之前，不妨先停下来想想你已经完成了什么。在 Phases 2 和 3 中，你成功让程序执行了由你自己设计的机器代码。如果 `CTARGET` 是一个网络服务器，那么你其实已经能够把自己的代码注入到远程机器中执行了。在 Phase 4 中，你又绕过了现代系统用来防御缓冲区溢出攻击的两项主要机制。虽然你没有注入新代码，但你已经能通过把已有代码片段拼接起来，构造出一种新的“程序”。到这里为止，你已经拿到了 95/100 分，这是非常不错的成绩。如果你还有其他更紧急的事情，现在停下来其实也是合理的。

Phase 5 要求你在 `RTARGET` 上使用 ROP 攻击，调用函数 `touch3`，并向它传入一个指向你 `cookie` 字符串表示的指针。这件事看上去似乎并不比“用 ROP 调用 `touch2`”难多少，但我们故意把它设计得更难了。更何况，Phase 5 只值 5 分，而这个分值并不能真实反映你需要花费的努力。把它看作一个额外加分题会更合适，适合那些想要超出课程常规要求的同学去挑战。

Figure 3 列出了你在这一步中会用到的几类指令编码：

- A 部分：`movq` 指令编码。
- B 部分：`popq` 指令编码。
- C 部分：`movl` 指令编码。
- D 部分：2 字节的 functional nop 指令编码。

要解决 Phase 5，你可以使用 `rtarget` 中 `start_farm` 到 `end_farm` 之间区域的 gadgets。除了 Phase 4 用到的那些 gadgets 外，这个扩展后的 gadget farm 还包含了不同 `movl` 指令的编码，如 Figure 3C 所示。该区域中的字节序列里还包含一些 2 字节的 functional nops，也就是说，它们不会改变任何寄存器或内存值。Figure 3D 中的 `andb %al,%al` 等指令就是这样的例子：它们操作的是某些寄存器的低字节，但不会改变寄存器的实际值。

### 一些建议：

- 你需要重新回顾一下 `movl` 指令对寄存器高 4 个字节的影响，教材第 183 页有相关说明。

- 官方解法需要 8 个 gadgets（其中并不是所有 gadget 都互不相同）。

祝你好运，玩得开心！

### A 使用 H EX 2 RAW

`HEX2RAW` 接受的输入是十六进制格式字符串。在这种格式中，每个字节都由两位十六进制数字表示。例如，字符串 `"012345"` 可以写成十六进制格式 `"30 31 32 33 34 35 00 ."`（回忆一下：十进制数字 `x` 的 ASCII 码是 `0x3x`，字符串结尾则用空字节表示）。

传给 `HEX2RAW` 的十六进制字符之间必须用空白字符（空格或换行）隔开。我们建议你在调试阶段，用换行把 exploit string 的不同组成部分分开，这样更清晰。

`HEX2RAW` 支持 C 风格块注释，因此你可以给 exploit string 的不同部分加上标记。例如：

```c
c7 c1  f0  11  40 00  /*  mov
                                       $0x40011f0,%rcx     */
```

请务必在注释起始和结束标记（`"/*"`、`"*/"`）两侧留出空格，这样这些注释才能被正确忽略。

如果你把十六进制格式的 exploit string 写在文件 `exploit.txt` 中，那么你可以用多种方式把对应的原始字符串传给 `CTARGET` 或 `RTARGET`：

1. 你可以通过一系列管道，把字符串先传给 `HEX2RAW`：

```text
unix> cat exploit.txt | ./hex2raw | ./ctarget
```

1. 你也可以先把原始字符串保存到文件里，再使用输入重定向：

```text
unix> ./hex2raw < exploit.txt > exploit-raw.txt
unix> ./ctarget < exploit-raw.txt
```

这种方式在 `GDB` 中运行时同样适用：

```text
unix> gdb ctarget
(gdb) run < exploit-raw.txt
```

1. 你还可以把原始字符串保存到文件中，并把该文件名作为命令行参数传入：

```text
unix> ./hex2raw < exploit.txt > exploit-raw.txt
unix> ./ctarget -i exploit-raw.txt
```

这种方式在 `GDB` 中运行时也同样适用。

### B 生成字节码

把 `GCC` 当作汇编器、把 `OBJDUMP` 当作反汇编器使用，是生成某段指令序列字节码的一种非常方便的方法。例如，假设你写了一个文件 `example.s`，其中包含以下汇编代码：

```asm
# Example   of  hand-generated     assembly   code
          pushq
                    $0xabcdef
                                            # Push  value   onto  stack
          addq
                    $17,%rax
                                            # Add  17  to  %rax
          movl
                    %eax,%edx
                                            # Copy  lower   32  bits  to %edx
```

代码中既可以混合指令，也可以混合数据。任何位于 `#` 右侧的内容都会被视为注释。

接着你可以对这个文件进行汇编和反汇编：

```text
unix> gcc -c example.s
unix> objdump -d example.o > example.d
```

生成的 `example.d` 文件内容如下：

example.o: file format elf64-x86-64

```asm
Disassembly    of  section   .text:

0000000000000000     <.text>:
    0: 68  ef  cd  ab 00
                                   pushq
                                            $0xabcdef
    5: 48  83  c0  11
                                   add
                                            $0x11,%rax
    9: 89  c2
                                   mov
                                            %eax,%edx
```

底部这些行展示了从汇编指令生成的机器码。每一行左侧的十六进制数字表示该指令的起始地址（从 0 开始），冒号后面的十六进制字节则表示该指令的字节编码。由此可以看出，指令 `push $0xABCDEF` 的十六进制字节码是 `68 ef cd ab 00`。

根据这个文件，你可以提取出如下字节序列：

```text
ef cd  ab  00  48 83  c0  11  89 c2
```

然后把这个字符串传给 `HEX2RAW`，就能为目标程序生成一条输入字符串。另一种做法是，你可以编辑 `example.d`，去掉无关内容，并加入 C 风格注释以提升可读性，例如变成：

```asm
ef cd  ab  00
                     /*  pushq
                                  $0xabcdef
                                               * /
83 c0  11
                     /*  add
                                  $0x11,%rax   */
c2
                     /*  mov
                                  %eax,%edx
                                               * /
```

这同样是一个合法的输入，你可以先把它传给 `HEX2RAW`，再送给某个目标程序。

### 参考文献

[1] R. Roemer, E. Buchanan, H. Shacham, and S. Savage. Return-oriented programming: Systems, languages, and applications. ACM Transactions on Information System Security, 15(1):2:1–2:34, March 2012.

[2] E. J. Schwartz, T. Avgerinos, and D. Brumley. Q: Exploit hardening made easy. In USENIX Security Symposium, 2011.
