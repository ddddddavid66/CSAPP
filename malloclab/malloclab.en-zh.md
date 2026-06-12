# Malloc Lab:        Writing a Dynamic Storage Allocator

CS 213, Fall 2001  
Assigned: Friday Nov. 2, Due: Tuesday Nov. 20, 11:59PM

Cory Williams (cgw@andrew.cmu.edu) is the lead person for this assignment.

### 1 Introduction

In this lab you will be writing a dynamic storage allocator for C programs, i.e., your own version of the malloc, free and realloc routines. You are encouraged to explore the design space creatively and implement an allocator that is correct, efficient and fast.

### 2 Logistics

You may work in a group of up to two people. Any clarifications and revisions to the assignment will be posted on the course Web page.

### 3 Hand Out Instructions

> SITE-SPECIFIC: Insert a paragraph here that explains how students should download the malloclab-handout.tar file.

Start by copying malloclab-handout.tar to a protected directory in which you plan to do your work. Then give the command: tar xvf malloclab-handout.tar. This will cause a number of files to be unpacked into the directory. The only file you will be modifying and handing in is mm.c. The mdriver.c program is a driver program that allows you to evaluate the performance of your solution. Use the command make to generate the driver code and run it with the command ./mdriver -V. (The -V flag displays helpful summary information.)

Looking at the file mm.c you'll notice a C structure team into which you should insert the requested identifying information about the one or two individuals comprising your programming team. Do this right away so you don't forget.

When you have completed the lab, you will hand in only one file (mm.c), which contains your solution.

### 4 How to Work on the Lab

Your dynamic storage allocator will consist of the following four functions, which are declared in mm.h and defined in mm.c.

int mm_init(void); void *mm_malloc(size_t size); void mm_free(void *ptr); void *mm_realloc(void *ptr, size_t size);

The mm.c file we have given you implements the simplest but still functionally correct malloc package that we could think of. Using this as a starting place, modify these functions (and possibly define other private static functions), so that they obey the following semantics:

- mm

init: Before calling mm

malloc mm

realloc or mm

free, the application program (i.e., the trace-driven driver program that you will use to evaluate your implementation) calls mm

init to perform any necessary initializations, such as allocating the initial heap area. The return value should be -1 if there was a problem in performing the initialization, 0 otherwise.

- mm

malloc: The mm

malloc routine returns a pointer to an allocated block payload of at least size bytes. The entire allocated block should lie within the heap region and should not overlap with any other allocated chunk.

We will comparing your implementation to the version of malloc supplied in the standard C library (libc). Since the libc malloc always returns payload pointers that are aligned to 8 bytes, your malloc implementation should do likewise and always return 8-byte aligned pointers.

- mm

free: The mm

free routine frees the block pointed to by ptr. It returns nothing. This routine is only guaranteed to work when the passed pointer (ptr) was returned by an earlier call to mm

malloc or mm

realloc and has not yet been freed.

- mm

realloc: The mm

realloc routine returns a pointer to an allocated region of at least size bytes with the following constraints.

  - if ptr is NULL, the call is equivalent to mm

malloc(size);

  - if size is equal to zero, the call is equivalent to mm

free(ptr);

  - if ptr is not NULL, it must have been returned by an earlier call to mm

malloc or mm

realloc. The call to mm

realloc changes the size of the memory block pointed to by ptr (the old block) to size bytes and returns the address of the new block. Notice that the address of the new block might be the same as the old block, or it might be different, depending on your implementation, the amount of internal fragmentation in the old block, and the size of the realloc request. The contents of the new block are the same as those of the old ptr block, up to the minimum of the old and new sizes. Everything else is uninitialized. For example, if the old block is 8 bytes and the new block is 12 bytes, then the first 8 bytes of the new block are identical to the first 8

bytes of the old block and the last 4 bytes are uninitialized. Similarly, if the old block is 8 bytes and the new block is 4 bytes, then the contents of the new block are identical to the first 4 bytes of the old block.

These semantics match the the semantics of the corresponding libc malloc, realloc, and free routines. Type man malloc to the shell for complete documentation.

### 5 Heap Consistency Checker

Dynamic memory allocators are notoriously tricky beasts to program correctly and efficiently. They are difficult to program correctly because they involve a lot of untyped pointer manipulation. You will find it very helpful to write a heap checker that scans the heap and checks it for consistency.

Some examples of what a heap checker might check are:

- Is every block in the free list marked as free?

- Are there any contiguous free blocks that somehow escaped coalescing?

- Is every free block actually in the free list?

- Do the pointers in the free list point to valid free blocks?

- Do any allocated blocks overlap?

- Do the pointers in a heap block point to valid heap addresses?

Your heap checker will consist of the function int mm

check(void) in mm.c. It will check any invariants or consistency conditions you consider prudent. It returns a nonzero value if and only if your heap is consistent. You are not limited to the listed suggestions nor are you required to check all of them. You are encouraged to print out error messages when mm

check fails.

This consistency checker is for your own debugging during development. When you submit mm.c, make sure to remove any calls to mm

check as they will slow down your throughput. Style points will be given for your mm

check function. Make sure to put in comments and document what you are checking.

### 6 Support Routines

The memlib.c package simulates the memory system for your dynamic memory allocator. You can invoke the following functions in memlib.c:

- void *mem

sbrk(int incr): Expands the heap by incr bytes, where incr is a positive non-zero integer and returns a generic pointer to the first byte of the newly allocated heap area. The semantics are identical to the Unix sbrk function, except that mem

sbrk accepts only a positive non-zero integer argument.

- void *mem

heap

lo(void): Returns a generic pointer to the first byte in the heap.

- void *mem

heap

hi(void): Returns a generic pointer to the last byte in the heap.

- size

t mem

heapsize(void): Returns the current size of the heap in bytes.

- size

t mem

pagesize(void): Returns the system's page size in bytes (4K on Linux systems).

### 7 The Trace-driven Driver Program

The driver program mdriver.c in the malloclab-handout.tar distribution tests your mm.c package for correctness, space utilization, and throughput. The driver program is controlled by a set of trace files that are included in the malloclab-handout.tar distribution. Each trace file contains a sequence of allocate, reallocate, and free directions that instruct the driver to call your mm

malloc, mm

realloc, and mm

free routines in some sequence. The driver and the trace files are the same ones we will use when we grade your handin mm.c file.

The driver mdriver.c accepts the following command line arguments:

- -t <tracedir>: Look for the default trace files in directory tracedir instead of the default directory defined in config.h.

- -f <tracefile>: Use one particular tracefile for testing instead of the default set of tracefiles.

- -h: Print a summary of the command line arguments.

- -l: Run and measure libc malloc in addition to the student's malloc package.

- -v: Verbose output. Print a performance breakdown for each tracefile in a compact table.

- -V: More verbose output. Prints additional diagnostic information as each trace file is processed. Useful during debugging for determining which trace file is causing your malloc package to fail.

### 8 Programming Rules

- You should not change any of the interfaces in mm.c.

- You should not invoke any memory-management related library calls or system calls. This excludes the use of malloc, calloc, free, realloc, sbrk, brk or any variants of these calls in your code.

- You are not allowed to define any global or static compound data structures such as arrays, structs, trees, or lists in your mm.c program. However, you are allowed to declare global scalar variables such as integers, floats, and pointers in mm.c.

- For consistency with the libc malloc package, which returns blocks aligned on 8-byte boundaries, your allocator must always return pointers that are aligned to 8-byte boundaries. The driver will enforce this requirement for you.

### 9 Evaluation

You will receive zero points if you break any of the rules or your code is buggy and crashes the driver. Otherwise, your grade will be calculated as follows:

- Correctness (20 points). You will receive full points if your solution passes the correctness tests performed by the driver program. You will receive partial credit for each correct trace.

- Performance (35 points). Two performance metrics will be used to evaluate your solution:

  - Space utilization: The peak ratio between the aggregate amount of memory used by the driver (i.e., allocated via mm

malloc or mm

realloc but not yet freed via mm

free) and the size of the heap used by your allocator. The optimal ratio equals to 1. You should find good policies to minimize fragmentation in order to make this ratio as close as possible to the optimal.

  - Throughput: The average number of operations completed per second.

The driver program summarizes the performance of your allocator by computing a performance index, P, which is a weighted sum of the space utilization and throughput

$$
P = wU + (1 - w)\min\left(1, \frac{T}{T_{\mathrm{libc}}}\right)
$$

where U is your space utilization, T is your throughput, and Tlibc is the estimated throughput of libc malloc on your system on the default traces.1 The performance index favors space utilization over throughput, with a default of w = 0.6.

Observing that both memory and CPU cycles are expensive system resources, we adopt this formula to encourage balanced optimization of both memory utilization and throughput. Ideally, the performance index will reach $P = w + (1 - w) = 1$ or 100%. Since each metric will contribute at most w and 1 - w to the performance index, respectively, you should not go to extremes to optimize either the memory utilization or the throughput only. To receive a good score, you must achieve a balance between utilization and throughput.

- Style (10 points).

  - Your code should be decomposed into functions and use as few global variables as possible.

  - Your code should begin with a header comment that describes the structure of your free and allocated blocks, the organization of the free list, and how your allocator manipulates the free list. each function should be preceeded by a header comment that describes what the function does.

1The value for Tlibc is a constant in the driver (600 Kops/s) that your instructor established when they configured the program.

  - Each subroutine should have a header comment that describes what it does and how it does it.

  - Your heap consistency checker mm

check should be thorough and well-documented.

You will be awarded 5 points for a good heap consistency checker and 5 points for good program structure and comments.

### 10 Handin Instructions

> SITE-SPECIFIC: Insert a paragraph here that explains how the students should hand in their solution mm.c files.

### 11 Hints

- Use the mdriver -f option. During initial development, using tiny trace files will simplify debugging and testing. We have included two such trace files (short1,2-bal.rep) that you can use for initial debugging.

- Use the mdriver -v and -V options. The -v option will give you a detailed summary for each trace file. The -V will also indicate when each trace file is read, which will help you isolate errors.

- Compile with gcc -g and use a debugger. A debugger will help you isolate and identify out of bounds memory references.

- Understand every line of the malloc implementation in the textbook. The textbook has a detailed example of a simple allocator based on an implicit free list. Use this is a point of departure. Don't start working on your allocator until you understand everything about the simple implicit list allocator.

- Encapsulate your pointer arithmetic in C preprocessor macros. Pointer arithmetic in memory managers is confusing and error-prone because of all the casting that is necessary. You can reduce the complexity significantly by writing macros for your pointer operations. See the text for examples.

- Do your implementation in stages. The first 9 traces contain requests to malloc and free. The last 2 traces contain requests for realloc, malloc, and free. We recommend that you start by getting your malloc and free routines working correctly and efficiently on the first 9 traces. Only then should you turn your attention to the realloc implementation. For starters, build realloc on top of your existing malloc and free implementations. But to get really good performance, you will need to build a stand-alone realloc.

- Use a profiler. You may find the gprof tool helpful for optimizing performance.

- Start early! It is possible to write an efficient malloc package with a few pages of code. However, we can guarantee that it will be some of the most difficult and sophisticated code you have written so far in your career. So start early, and good luck!

---

# 中文译文

# Malloc Lab：编写动态存储分配器

CS 213，2001 年秋季  
布置时间：11 月 2 日（周五），截止时间：11 月 20 日（周二）11:59PM

Cory Williams (cgw@andrew.cmu.edu) 是本次作业的负责人。

### 1 引言

在本实验中，你将为 C 程序编写一个 dynamic storage allocator（动态存储分配器），也就是你自己的 `malloc`、`free` 和 `realloc` 实现。我们鼓励你有创造性地探索设计空间，写出一个既正确、又高效、又快速的分配器。

### 2 安排

你最多可以两人一组完成本实验。与作业有关的所有澄清和修订都会发布在课程网页上。

### 3 讲义文件说明

> SITE-SPECIFIC：在这里插入一段说明，解释学生应如何下载 `malloclab-handout.tar`。

首先，把 `malloclab-handout.tar` 复制到一个受保护的目录中，并准备在该目录中完成实验。然后执行命令：`tar xvf malloclab-handout.tar`。这会把若干文件解压到当前目录中。你唯一需要修改并提交的文件是 `mm.c`。`mdriver.c` 是一个驱动程序，用来评估你解法的性能。使用 `make` 命令可以生成驱动程序，然后用 `./mdriver -V` 运行它。（`-V` 参数会显示一些有帮助的汇总信息。）

打开 `mm.c` 后，你会看到一个名为 `team` 的 C 结构体，你需要在其中填写组成你编程小组的一位或两位成员的身份信息。请马上完成这一步，以免之后忘记。

完成实验后，你只需要提交一个文件：`mm.c`，其中包含你的解答。

### 4 如何完成本实验

你的 dynamic storage allocator 需要包含以下四个函数，它们在 `mm.h` 中声明，并在 `mm.c` 中定义：

`int mm_init(void); void *mm_malloc(size_t size); void mm_free(void *ptr); void *mm_realloc(void *ptr, size_t size);`

我们提供给你的 `mm.c` 实现了一个我们能想到的最简单、但功能上仍然正确的 `malloc` 包。请以它为起点，修改这些函数（并按需定义其他私有 `static` 函数），使它们满足以下语义要求：

- `mm_init`：在应用程序（也就是用于评估你实现的 trace-driven 驱动程序）调用 `mm_malloc`、`mm_realloc` 或 `mm_free` 之前，会先调用 `mm_init` 完成必要的初始化，例如分配初始堆空间。如果初始化过程中出现问题，它应返回 `-1`；否则返回 `0`。

- `mm_malloc`：`mm_malloc` 需要返回一个指向已分配 block payload 的指针，该 payload 至少有 `size` 个字节。整个已分配块必须完全位于 heap 区域内，并且不得与其他已分配块重叠。

我们会把你的实现与标准 C 库（`libc`）中的 `malloc` 版本进行比较。由于 `libc malloc` 总是返回按 8 字节对齐的 payload 指针，所以你的 `malloc` 也必须做到这一点，始终返回 8-byte aligned 指针。

- `mm_free`：`mm_free` 负责释放 `ptr` 指向的块，不返回任何值。只有当传入的指针 `ptr` 是由之前的 `mm_malloc` 或 `mm_realloc` 返回、且尚未被释放时，这个函数的行为才有保证。

- `mm_realloc`：`mm_realloc` 应返回一个至少有 `size` 字节的新已分配区域，并满足以下条件：

  - 如果 `ptr` 是 `NULL`，那么这个调用等价于 `mm_malloc(size);`
  - 如果 `size` 等于 `0`，那么这个调用等价于 `mm_free(ptr);`
  - 如果 `ptr` 不是 `NULL`，那么它必须来自之前一次 `mm_malloc` 或 `mm_realloc`。此时 `mm_realloc` 会把 `ptr` 指向的旧块大小改为 `size` 字节，并返回新块地址。新块地址可能与旧块相同，也可能不同，这取决于你的实现、旧块中的内部碎片情况，以及本次 `realloc` 的大小请求。新块中的内容应与旧块内容保持一致，但只保证在“旧大小与新大小的较小者”范围内相同，其余部分未初始化。例如，如果旧块是 8 字节而新块是 12 字节，那么新块前 8 个字节与旧块前 8 个字节完全相同，后 4 个字节未初始化；反过来，如果旧块是 8 字节而新块是 4 字节，那么新块的内容应与旧块前 4 个字节一致。

这些语义与 `libc` 中对应的 `malloc`、`realloc` 和 `free` 完全一致。可以在 shell 中执行 `man malloc` 查看完整文档。

### 5 Heap 一致性检查器

动态内存分配器要写得既正确又高效，是出了名地困难。困难的重要原因之一，是它涉及大量未带类型信息的指针操作。因此，编写一个 heap checker（堆一致性检查器）会对你非常有帮助：它可以扫描整个 heap，并检查其中是否保持一致。

一个 heap checker 可能检查的内容包括：

- free list 中的每个 block 是否都被标记为 free？
- 是否存在本应被合并、却没有被 coalescing 的相邻空闲块？
- 每一个 free block 是否真的都在 free list 中？
- free list 中的指针是否都指向合法的 free blocks？
- 是否有任何已分配块发生重叠？
- heap 中的指针字段是否都指向合法的 heap 地址？

你的 heap checker 需要由 `mm.c` 中的函数 `int mm_check(void)` 构成。它应检查你认为合理的各种不变量和一致性条件。只有当你的 heap 状态一致时，它才返回非零值。你既不限于上面列出的检查项，也不要求必须全部实现。我们鼓励你在 `mm_check` 失败时打印错误信息。

这个一致性检查器主要是你开发时用于调试的工具。提交 `mm.c` 之前，请确保删除所有对 `mm_check` 的调用，因为它们会显著降低 throughput（吞吐量）。我们会为 `mm_check` 的风格给分，所以请务必添加注释，并清楚说明你检查了哪些内容。

### 6 支持例程

`memlib.c` 模拟了你的 dynamic memory allocator 所使用的内存系统。你可以调用其中的以下函数：

- `void *mem_sbrk(int incr)`：把 heap 扩展 `incr` 字节，其中 `incr` 必须是正的非零整数。返回值是一个通用指针，指向新分配 heap 区域的第一个字节。它的语义与 Unix 的 `sbrk` 相同，只不过 `mem_sbrk` 只接受正的非零整数参数。

- `void *mem_heap_lo(void)`：返回一个通用指针，指向 heap 的第一个字节。

- `void *mem_heap_hi(void)`：返回一个通用指针，指向 heap 的最后一个字节。

- `size_t mem_heapsize(void)`：返回当前 heap 的字节大小。

- `size_t mem_pagesize(void)`：返回系统的页大小（在 Linux 上为 4K）。

### 7 基于 trace 的驱动程序

`malloclab-handout.tar` 中的驱动程序 `mdriver.c` 会从 correctness（正确性）、space utilization（空间利用率）和 throughput（吞吐量）三个方面测试你的 `mm.c`。这个驱动程序由一组 trace files 控制，这些文件也包含在分发包中。每个 trace file 都包含一串 `allocate`、`reallocate` 和 `free` 指令，驱动程序会据此按顺序调用你的 `mm_malloc`、`mm_realloc` 和 `mm_free`。驱动程序和这些 trace files 也正是我们评阅你提交的 `mm.c` 时所使用的内容。

驱动程序 `mdriver.c` 接受以下命令行参数：

- `-t <tracedir>`：到目录 `tracedir` 中查找默认 trace files，而不是使用 `config.h` 中定义的默认目录。
- `-f <tracefile>`：只使用某一个特定的 `tracefile` 进行测试，而不是默认整套 trace files。
- `-h`：打印命令行参数摘要。
- `-l`：除了学生自己的 `malloc` 包外，也运行并测量 `libc malloc`。
- `-v`：输出详细信息。以紧凑表格形式打印每个 tracefile 的性能分解。
- `-V`：输出更详细的信息。在处理每个 trace file 时打印额外诊断内容，对调试“究竟是哪一个 trace file 让你的 `malloc` 包失败”非常有帮助。

### 8 编程规则

- 不要修改 `mm.c` 中任何已有接口。
- 不要调用任何与内存管理相关的库函数或系统调用。这意味着你不能在代码中使用 `malloc`、`calloc`、`free`、`realloc`、`sbrk`、`brk` 或它们的任何变体。
- 你不能在 `mm.c` 中定义任何全局或静态的复合数据结构，比如数组、结构体、树或链表。不过，你可以定义全局标量变量，例如整数、浮点数和指针。
- 为了与 `libc malloc` 保持一致，由于它返回的是按 8 字节边界对齐的块，你的分配器也必须始终返回按 8 字节对齐的指针。驱动程序会自动检查这一点。

### 9 评分

如果你违反了任意规则，或者代码有 bug 并导致驱动程序崩溃，那么你将得到 0 分。否则，你的成绩将按如下方式计算：

- Correctness（20 分）：如果你的解法通过驱动程序执行的正确性测试，就能拿到满分。每通过一个正确的 trace 都会得到部分分数。

- Performance（35 分）：我们会用两个性能指标来评估你的解法：

  - Space utilization（空间利用率）：驱动程序使用的总内存（也就是通过 `mm_malloc` 或 `mm_realloc` 分配、但尚未通过 `mm_free` 释放的部分）与分配器实际使用 heap 大小之间的峰值比率。最优值为 1。你需要选择合适策略来减少 fragmentation（碎片），使这个比率尽可能接近最优值。

  - Throughput（吞吐量）：每秒完成操作的平均数量。

驱动程序会通过计算 performance index（性能指数）`P` 来总结你的分配器性能，它是空间利用率和吞吐量的加权和：

$$
P = wU + (1 - w)\min\left(1, \frac{T}{T_{\mathrm{libc}}}\right)
$$

其中，`U` 是空间利用率，`T` 是你的吞吐量，`Tlibc` 是在默认 traces 上测得的、系统中 `libc malloc` 的估计吞吐量。这个性能指标默认取 `w = 0.6`，也就是说它更偏向空间利用率而不是吞吐量。

考虑到内存和 CPU 周期都是昂贵的系统资源，我们采用这个公式来鼓励你在空间利用率和吞吐量之间做平衡优化。理想情况下，性能指数可以达到 `P = w + (1 - w) = 1`，也就是 100%。由于空间利用率最多只能贡献 `w`，吞吐量最多只能贡献 `1 - w`，因此你不应该把优化极端地偏向其中任意一方。要拿到高分，你必须在两者之间取得平衡。

- Style（10 分）：

  - 你的代码应合理拆分为多个函数，并尽量减少全局变量的使用。
  - 你的代码开头应有一个头部注释，描述 free blocks 与 allocated blocks 的结构、free list 的组织方式，以及你的分配器如何操作 free list。每个函数前也都应有头部注释，说明该函数的作用。
  - 每个子程序都应有说明“做什么”和“怎么做”的头部注释。
  - 你的 heap consistency checker `mm_check` 应尽可能全面，并有良好的文档说明。

如果你的 heap consistency checker 写得好，可以获得 5 分；如果整体程序结构和注释写得好，还可以再获得 5 分。

### 10 提交说明

> SITE-SPECIFIC：在这里插入一段说明，解释学生应如何提交自己的 `mm.c` 解答文件。

### 11 提示

- 使用 `mdriver -f` 选项。在最开始的开发阶段，先使用小型 trace files 会让调试和测试更简单。我们已经提供了两个这样的 trace files（`short1-bal.rep` 和 `short2-bal.rep`）供你初始调试使用。

- 使用 `mdriver -v` 和 `-V` 选项。`-v` 会给出每个 trace file 的详细摘要；`-V` 还会显示每个 trace file 被读取的时机，这会帮助你快速定位错误。

- 用 `gcc -g` 编译，并配合 debugger 使用。调试器能帮助你定位和识别越界内存访问。

- 读懂教材中 `malloc` 实现的每一行代码。教材中给出了一个基于 implicit free list（隐式空闲链表）的简单分配器详细示例。请把它作为你的出发点。在你彻底弄懂那个简单分配器之前，不要急着开始写自己的 allocator。

- 用 C 预处理宏封装指针运算。由于需要大量类型转换，memory manager 里的指针运算既容易混乱又容易出错。把常见的指针操作封装成宏，可以显著降低复杂度。教材里有相关示例。

- 分阶段实现。前 9 个 traces 只包含 `malloc` 和 `free` 请求；最后 2 个 traces 则同时包含 `realloc`、`malloc` 和 `free`。我们建议你先让 `malloc` 与 `free` 在前 9 个 traces 上正确且高效地工作，然后再处理 `realloc`。一开始可以把 `realloc` 构建在现有 `malloc` 和 `free` 之上；但如果你想获得真正优秀的性能，就必须实现一个独立优化过的 `realloc`。

- 使用 profiler。你可能会发现 `gprof` 工具对性能优化很有帮助。

- 尽早开始！虽然用几页代码就能写出一个高效的 `malloc` 包，但我们可以保证，这会是你迄今为止职业生涯中写过的最困难、也最复杂的一类代码。请尽早开工，祝你好运！
