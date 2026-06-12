# Cache Lab：理解高速缓存

15-213/18-213，2012 年秋季  
布置时间：2012 年 10 月 2 日（周二）

### 1 安排

这是一个个人项目。你必须在一台 64-bit x86-64 机器上完成本实验。

> SITE-SPECIFIC：在这里插入其他与课程安排相关的内容，例如如何寻求帮助。

### 2 概览

本实验将帮助你理解 cache memories（高速缓存）会如何影响 C 程序的性能。

实验分为两个部分。第一部分中，你将编写一个小型 C 程序（大约 200–300 行）来模拟 cache memory 的行为。第二部分中，你将优化一个小型矩阵转置函数，目标是尽量减少 cache misses（缓存未命中）的数量。

### 3 下载作业

> SITE-SPECIFIC：在这里插入一段说明，解释教师会如何把 `cachelab-handout.tar` 发给学生。

首先，把 `cachelab-handout.tar` 复制到一个受保护的 Linux 目录中，并准备在该目录里完成实验。然后执行以下命令：

`linux> tar xvf cachelab-handout.tar`

这会创建一个名为 `cachelab-handout` 的目录，其中包含若干文件。你需要修改的文件只有两个：`csim.c` 和 `trans.c`。编译这些文件的方法如下：

`linux> make clean linux> make`

警告：不要让 Windows 的 `WinZip` 或浏览器自动帮你解压 `.tar` 文件。正确做法是把文件保存到 Linux 目录中，并使用 Linux 的 `tar` 程序来解压。一般来说，在这门课里你绝不应该使用 Linux 以外的平台来修改这些文件，否则很可能导致数据甚至重要工作丢失。

### 4 说明

实验分为两部分。Part A 要实现一个 cache simulator（缓存模拟器）；Part B 要编写一个针对 cache 性能优化过的 matrix transpose（矩阵转置）函数。

### 4.1 参考 trace 文件

handout 目录中的 `traces` 子目录包含一组 reference trace files（参考跟踪文件），我们会用它们来评估你在 Part A 中编写的 cache simulator 是否正确。这些 trace 文件由一个名为 `valgrind` 的 Linux 程序生成。例如，在命令行输入：

`linux> valgrind --log-fd=1 --tool=lackey -v --trace-mem=yes ls -l`

这个命令会运行可执行程序 `ls -l`，按发生顺序记录它的每一次内存访问，并把这些记录输出到标准输出。

Valgrind 的内存 trace 格式如下：

`I 0400d7d4,8 M 0421c7f0,4 L 04f6b868,8 S 7ff0005c8,8`

每一行表示一次或两次内存访问，格式为：

`[space]operation address,size`

其中，`operation` 字段表示内存访问类型：`I` 表示 instruction load（取指），`L` 表示 data load（数据读），`S` 表示 data store（数据写），`M` 表示 data modify（先读后写）。`I` 前面永远没有空格，而 `M`、`L`、`S` 前面总是有一个空格。`address` 字段给出 64 位十六进制内存地址，`size` 字段给出本次访问的字节数。

### 4.2 Part A：编写 Cache Simulator

在 Part A 中，你需要在 `csim.c` 中实现一个 cache simulator。它以一份 valgrind 内存 trace 作为输入，模拟 cache memory 在这份 trace 上的 hit/miss 行为，并输出 hits、misses 和 evictions 的总数。

我们已经提供了一个参考 cache simulator 的二进制可执行文件，名为 `csim-ref`。它能够模拟任意大小、任意相联度的 cache 在 valgrind trace 上的行为，并在需要淘汰 cache line 时采用 `LRU (least-recently used)` 替换策略。

参考模拟器接受以下命令行参数：

`Usage: ./csim-ref [-hv] -s <s> -E <E> -b <b> -t <tracefile>`

- `-h`：可选帮助参数，打印用法信息。
- `-v`：可选详细模式，显示 trace 信息。
- `-s <s>`：组索引位数（`S = 2^s` 为组数）。
- `-E <E>`：相联度（每组的行数）。
- `-b <b>`：块偏移位数（`B = 2^b` 为块大小）。
- `-t <tracefile>`：要重放的 valgrind trace 文件名。

这些命令行参数采用的是 CS:APP2e 第 597 页中使用的记号 `(s, E, b)`。例如：

`linux> ./csim-ref -s 4 -E 1 -b 4 -t traces/yi.trace hits:4 misses:5 evictions:3`

其详细模式下的同一示例如下：

`linux> ./csim-ref -v -s 4 -E 1 -b 4 -t traces/yi.trace L 10,1 miss M 20,1 miss hit L 22,1 hit S 18,1 hit L 110,1 miss eviction L 210,1 miss eviction M 12,1 miss eviction hit hits:4 misses:5 evictions:3`

Part A 的任务就是补全 `csim.c`，让它接受与参考模拟器相同的命令行参数，并产生完全一致的输出。注意，这个文件几乎是空的，你需要从头实现它。

### Part A 编程规则

- 在 `csim.c` 的文件头注释中写上你的姓名和 `loginID`。
- 你的 `csim.c` 必须在没有警告的情况下编译通过，才能获得分数。
- 你的模拟器必须对任意的 `s`、`E` 和 `b` 都正确工作。这意味着你需要使用 `malloc` 为模拟器的数据结构动态分配空间。关于 `malloc`，请查看 `man malloc`。
- 在本实验中，我们只关心 data cache（数据缓存）的性能，因此你的模拟器应忽略所有 instruction cache 访问（也就是那些以 `I` 开头的行）。请记住：valgrind 总是把 `I` 放在第一列（前面没有空格），而把 `M`、`L`、`S` 放在第二列（前面有一个空格）。这会帮助你正确解析 trace。
- 为了在 Part A 中获得分数，你必须在 `main` 函数结束前调用 `printSummary`，并传入 hits、misses 与 evictions 的总数：

`printSummary(hit_count, miss_count, eviction_count);`

- 在本实验中，你可以假设所有内存访问都天然对齐，也就是说一次访问永远不会跨越 block 边界。基于这个假设，你可以忽略 valgrind trace 中的请求大小。

### 4.3 Part B：优化矩阵转置

在 Part B 中，你要在 `trans.c` 中编写一个 transpose（转置）函数，使它尽可能少地产生 cache misses。

设 `A` 表示一个矩阵，`Aij` 表示它第 `i` 行第 `j` 列的元素。矩阵 `A` 的转置记作 `A^T`，满足 `A_{ij} = A^T_{ji}`。

为了帮助你入门，我们已经在 `trans.c` 中提供了一个示例转置函数，它会把 `N × M` 的矩阵 `A` 转置后存入 `M × N` 的矩阵 `B`：

`char trans_desc[] = "Simple row-wise scan transpose"; void trans(int M, int N, int A[N][M], int B[M][N])`

这个示例函数虽然是正确的，但效率不高，因为它的访问模式会导致相对较多的 cache misses。

你在 Part B 的任务，是编写一个类似的函数 `transpose_submit`，让它在不同尺寸矩阵上尽可能减少 cache misses：

`char transpose_submit_desc[] = "Transpose submission"; void transpose_submit(int M, int N, int A[N][M], int B[M][N]);`

不要修改 `transpose_submit` 的描述字符串 `"Transpose submission "`。自动评分器会通过这个字符串来识别应该用哪个转置函数进行正式评分。

### Part B 编程规则

- 在 `trans.c` 的头部注释中写上你的姓名和 `loginID`。
- `trans.c` 中的代码必须无警告编译通过才能获得分数。
- 每个转置函数中，你最多只能定义 12 个 `int` 类型的局部变量。
- 你不能通过使用 `long` 类型变量，或者使用 bit tricks（位技巧）在一个变量里塞多个值的方式来绕过前一条规则。
- 你的转置函数不能使用递归。
- 如果你使用辅助函数，那么从顶层转置函数到辅助函数调用链的任意时刻，栈上局部变量总数都不能超过 12 个。例如，如果顶层函数有 8 个变量，然后调用一个有 4 个变量的函数，而这个函数又调用一个有 2 个变量的函数，那么此时栈上总共有 14 个变量，这就违反了规则。
- 你的转置函数不能修改数组 `A`。但你可以任意修改数组 `B` 的内容。
- 你**不允许**在代码中定义任何数组，也不能使用任何形式的 `malloc`。

### 5 评分

这一节说明你的工作会如何评分。实验总分为 60 分：

- Part A：27 分
- Part B：26 分
- Style：7 分

### 5.1 Part A 的评分

对于 Part A，我们会在不同的 cache 参数和 trace 文件上运行你的 cache simulator。总共有 8 个测试用例，前 7 个各值 3 分，最后 1 个值 6 分：

`linux> ./csim -s 1 -E 1 -b 1 -t traces/yi2.trace linux> ./csim -s 4 -E 2 -b 4 -t traces/yi.trace linux> ./csim -s 2 -E 1 -b 4 -t traces/dave.trace linux> ./csim -s 2 -E 1 -b 3 -t traces/trans.trace linux> ./csim -s 2 -E 2 -b 3 -t traces/trans.trace`

脚注说明：之所以限制局部变量数量，是因为我们的测试代码无法统计对栈的引用。我们希望你减少对栈的依赖，并把注意力集中在源数组和目标数组的访问模式上。

`linux> ./csim -s 2 -E 4 -b 3 -t traces/trans.trace linux> ./csim -s 5 -E 1 -b 5 -t traces/trans.trace linux> ./csim -s 5 -E 1 -b 5 -t traces/long.trace`

你可以使用参考模拟器 `csim-ref` 来获得每个测试用例的正确答案。在调试阶段，可以使用 `-v` 选项查看每次 hit 和 miss 的详细记录。

对每个测试用例来说，只要你输出的 cache hits、misses 和 evictions 三个数字都正确，就能拿到该用例的满分。三项结果分别占该测试点分值的三分之一。也就是说，如果某个 3 分测试点里，你的 hits 和 misses 都正确，但 evictions 错了，那么你会得到 2 分。

### 5.2 Part B 的评分

对于 Part B，我们会在三种不同尺寸的输出矩阵上评估你的 `transpose_submit` 的正确性和性能：

- `32 × 32 (M = 32, N = 32)`
- `64 × 64 (M = 64, N = 64)`
- `61 × 67 (M = 61, N = 67)`

### 5.2.1 性能（26 分）

对于每一种矩阵尺寸，我们会先使用 `valgrind` 提取你的 `transpose_submit` 的地址访问 trace，再使用参考模拟器在参数 `(s = 5, E = 1, b = 5)` 的 cache 上回放该 trace。

你的性能分会随着 misses 数量 `m` 线性变化，直到达到某个阈值：

- `32 × 32`：当 `m < 300` 时得 8 分；当 `m > 600` 时得 0 分。
- `64 × 64`：当 `m < 1300` 时得 8 分；当 `m > 2000` 时得 0 分。
- `61 × 67`：当 `m < 2000` 时得 10 分；当 `m > 3000` 时得 0 分。

注意，只有代码正确，某一尺寸下的性能分才会被计入。你的代码只需要在这三种矩阵尺寸上正确即可，因此你完全可以专门针对这三种情况做优化。特别地，你可以显式检查输入尺寸，并为每种情况分别编写优化过的代码。

### 5.3 风格评分

代码风格部分共 7 分，由课程工作人员手工评定。风格指南可以在课程网站上找到。

课程工作人员还会检查你在 Part B 中是否非法使用数组，或者使用了过多的局部变量。

### 6 实验进行方式

### 6.1 进行 Part A

我们提供了一个自动评分程序 `test-csim`，它会在参考 trace 上测试你的 cache simulator 是否正确。运行测试之前，请确保已经先编译好模拟器：

`linux> make linux> ./test-csim Your simulator Reference simulator Points (s,E,b) Hits Misses Evicts Hits Misses Evicts 3 (1,1,1) 9 8 6 9 8 6 traces/yi2.trace 3 (4,2,4) 4 5 2 4 5 2 traces/yi.trace 3 (2,1,4) 2 3 1 2 3 1 traces/dave.trace 3 (2,1,3) 167 71 67 167 71 67 traces/trans.trace 3 (2,2,3) 201 37 29 201 37 29 traces/trans.trace 3 (2,4,3) 212 26 10 212 26 10 traces/trans.trace 3 (5,1,5) 231 7 0 231 7 0 traces/trans.trace 6 (5,1,5) 265189 21775 21743 265189 21775 21743 traces/long.trace 27`

对于每个测试点，它都会显示你获得的分数、cache 参数、输入 trace 文件，以及你的模拟器和参考模拟器的结果对比。

以下是一些完成 Part A 的建议：

- 初始调试时，请先使用较小的 traces，例如 `traces/dave.trace`。
- 参考模拟器支持可选的 `-v` 参数，会显示每次内存访问所导致的 hits、misses 和 evictions。虽然你**不必**在 `csim.c` 中实现这个功能，但我们强烈建议你实现它，这样你就可以直接把自己的模拟器行为和参考模拟器在同一份 trace 上的行为做对比。
- 我们建议你使用 `getopt` 函数来解析命令行参数。你会需要下面这些头文件：

`#include <getopt.h> #include <stdlib.h> #include <unistd.h>`

关于 `getopt` 的更多细节，请查看 `man 3 getopt`。

- 每一次数据读操作 `L` 或写操作 `S` 最多只会引发一次 cache miss。而修改操作 `M` 被视为“先读后写”同一地址，因此一次 `M` 操作可能产生两次 cache hit，或者产生一次 miss、一次 hit，再加上一次可能的 eviction。
- 如果你想使用 15-122 中的 `C0-style contracts`，我们也在 handout 目录中提供了 `contracts.h` 供你使用。

### 6.2 进行 Part B

我们还提供了一个自动评分程序 `test-trans.c`，它会测试你注册到自动评分器中的每一个转置函数的正确性和性能。

你最多可以在 `trans.c` 中注册 100 个不同版本的转置函数。每个版本的形式如下：

`/* Header comment */ char trans_simple_desc[] = "A simple transpose"; void trans_simple(int M, int N, int A[N][M], int B[M][N]) { /* your transpose code here */ }`

你可以通过下面这种形式，在 `trans.c` 的 `registerFunctions` 中把某个转置函数注册给自动评分器：

`registerTransFunction(trans_simple, trans_simple_desc);`

程序运行时，自动评分器会评估所有注册过的转置函数，并打印它们各自的结果。当然，其中必须有一个注册函数是你正式提交计分的 `transpose_submit`：

`registerTransFunction(transpose_submit, transpose_submit_desc);`

可以参考默认的 `trans.c`，了解这一机制是如何工作的。

自动评分器以矩阵大小作为输入。它会使用 `valgrind` 为每个已注册函数生成 trace，然后用参考模拟器在参数 `(s = 5, E = 1, b = 5)` 的 cache 上回放该 trace。

例如，如果你想在 `32 × 32` 的矩阵上测试自己注册的这些转置函数，可以先重新构建 `test-trans`，然后使用合适的 `M` 和 `N` 运行它：

`linux> make linux> ./test-trans -M 32 -N 32 Step 1: Evaluating registered transpose funcs for correctness: func 0 (Transpose submission): correctness: 1`

`func 1 (Simple row-wise scan transpose): correctness: 1 func 2 (column-wise scan transpose): correctness: 1 func 3 (using a zig-zag access pattern): correctness: 1`

`Step 2: Generating memory traces for registered transpose funcs.`

`Step 3: Evaluating performance of registered transpose funcs (s=5, E=1, b=5) func 0 (Transpose submission): hits:1766, misses:287, evictions:255 func 1 (Simple row-wise scan transpose): hits:870, misses:1183, evictions:1151 func 2 (column-wise scan transpose): hits:870, misses:1183, evictions:1151 func 3 (using a zig-zag access pattern): hits:1076, misses:977, evictions:945`

`Summary for official submission (func 0): correctness=1 misses=287`

在这个例子里，我们在 `trans.c` 中注册了 4 个不同的转置函数。`test-trans` 会测试所有这些已注册函数，分别显示结果，并抽取正式提交对应函数的结果。

以下是一些完成 Part B 的建议：

- `test-trans` 会把第 `i` 个函数的 trace 保存到文件 `trace.fi` 中。这些 trace 文件是非常有价值的调试工具，可以帮助你精确理解每个转置函数的 hits 和 misses 究竟来自哪里。想调试某个特定函数时，只需把它的 trace 用带详细模式的参考模拟器跑一遍：

`linux> ./csim-ref -v -s 5 -E 1 -b 5 -t trace.f0 S 68312c,1 miss L 683140,8 miss L 683124,4 hit L 683120,4 hit L 603124,4 miss eviction S 6431a0,4 miss ...`

- 因为你的转置函数是在 direct-mapped cache（直接映射缓存）上被评估的，所以 conflict misses（冲突未命中）会成为一个潜在问题。请特别思考代码中可能导致冲突 miss 的访问模式，尤其是主对角线附近。尽量设计能减少这些冲突 miss 的访问模式。
- Blocking（分块）是一种非常有效的减少 cache misses 的技术。你可以阅读下面的资料了解更多：

`http://csapp.cs.cmu.edu/public/waside/waside-blocking.pdf`

脚注说明：由于 `valgrind` 会引入许多与你代码本身无关的栈访问，我们已经把所有栈访问都从 trace 中过滤掉了。这也是为什么我们禁止使用局部数组，并限制局部变量个数。

### 6.3 整体运行

我们提供了一个驱动程序 `./driver.py`，它会对你的 simulator 和 transpose 代码进行一次完整评估。这与教师用来评估你提交结果的程序完全相同。它会用 `test-csim` 来评估你的模拟器，并用 `test-trans` 来评估你提交的转置函数在那三种矩阵尺寸下的表现，然后打印你的结果摘要以及得分。

要运行该驱动程序，请输入：

`linux> ./driver.py`

### 7 提交你的作业

每次你在 `cachelab-handout` 目录中执行 `make` 时，`Makefile` 都会生成一个名为 `userid-handin.tar` 的 tarball，其中包含你当前版本的 `csim.c` 和 `trans.c`。

> SITE-SPECIFIC：在这里插入说明，告诉学生在你们学校应该如何提交 `userid-handin.tar` 文件。

重要：不要在 Windows 或 Mac 机器上生成 handin tarball，也不要以其他压缩格式提交文件，例如 `.zip`、`.gzip` 或 `.tgz`。
