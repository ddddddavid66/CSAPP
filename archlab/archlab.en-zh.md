# Optimizing the Performance of a Pipelined Processor

CS 349, Summer 2015  
Assigned: June 6, Due: June 21, 11:59PM

Harry Bovik (bovik@cs.cmu.edu) is the lead person for this assignment.

## 1 Introduction

In this lab, you will learn about the design and implementation of a pipelined Y86-64 processor, optimizing both it and a benchmark program to maximize performance. You are allowed to make any semantics-preserving transformation to the benchmark program, or to make enhancements to the pipelined processor, or both. When you have completed the lab, you will have a keen appreciation for the interactions between code and hardware that affect the performance of your programs.

The lab is organized into three parts, each with its own handin. In Part A you will write some simple Y86-64 programs and become familiar with the Y86-64 tools. In Part B, you will extend the SEQ simulator with a new instruction. These two parts will prepare you for Part C, the heart of the lab, where you will optimize the Y86-64 benchmark program and the processor design.

## 2 Logistics

You will work on this lab alone.

Any clarifications and revisions to the assignment will be posted on the course Web page.

## 3 Handout Instructions

> SITE-SPECIFIC: Insert a paragraph here that explains how students should download the archlab-handout.tar file.

1. Start by copying the file archlab-handout.tar to a (protected) directory in which you plan to do your work.

1. Then give the command: tar xvf archlab-handout.tar. This will cause the following files to be unpacked into the directory: README, Makefile, sim.tar, archlab.pdf, and simguide.pdf.

1. Next, give the command tar xvf sim.tar. This will create the directory sim, which contains your personal copy of the Y86-64 tools. You will be doing all of your work inside this directory.

1. Finally, change to the sim directory and build the Y86-64 tools:

```text
unix> cd sim
unix> make clean; make
```

## 4 Part A

You will be working in directory sim/misc in this part.

Your task is to write and simulate the following three Y86-64 programs. The required behavior of these programs is defined by the example C functions in examples.c. Be sure to put your name and ID in a comment at the beginning of each program. You can test your programs by first assemblying them with the program YAS and then running them with the instruction set simulator YIS.

In all of your Y86-64 functions, you should follow the x86-64 conventions for passing function arguments, using registers, and using the stack. This includes saving and restoring any callee-save registers that you use.

### sum.ys: Iteratively sum linked list elements

Write a Y86-64 program sum.ys that iteratively sums the elements of a linked list. Your program should consist of some code that sets up the stack structure, invokes a function, and then halts. In this case, the function should be Y86-64 code for a function (sum_list) that is functionally equivalent to the C sum_list function in Figure 1. Test your program using the following three-element list:

```asm
# Sample   linked   list
.align   8
ele1:
          .quad  0x00a
          .quad  ele2
ele2:
          .quad  0x0b0
          .quad  ele3
ele3:
          .quad  0xc00
          .quad  0
```

```c
/*  linked   list  element   */

typedef   struct   ELE  {
       long  val;
       struct   ELE  *next;
}  *list_ptr;
/*  sum_list   -  Sum  the  elements   of  a linked   list  */

long  sum_list(list_ptr      ls)
{
        long  val  =  0;
        while   (ls)  {
             val  +=  ls->val;
             ls  = ls->next;

        }
        return   val;
}
/*  rsum_list   -  Recursive   version   of  sum_list   */

long  rsum_list(list_ptr      ls)
{
        if  (!ls)
             return   0;
        else  {
             long  val  =  ls->val;

             long  rest   = rsum_list(ls->next);
             return   val  + rest;
        }
}
/*  copy_block    - Copy  src  to  dest  and  return   xor  checksum   of  src  */

long  copy_block(long     *src,   long  *dest,   long  len)
{
        long  result   =  0;
        while   (len  > 0)  {
             long  val  =  *src++;
             *dest++   =  val;

             result   ^=  val;
             len--;
        }
        return   result;
}
```

*Figure 1: C versions of the Y86-64 solution functions. See sim/misc/examples.c*

### rsum.ys: Recursively sum linked list elements

Write a Y86-64 program rsum.ys that recursively sums the elements of a linked list. This code should be similar to the code in sum.ys, except that it should use a function rsum_list that recursively sums a list of numbers, as shown with the C function rsum_list in Figure 1. Test your program using the same three-element list you used for testing sum.ys.

### copy.ys: Copy a source block to a destination block

Write a program (copy.ys) that copies a block of words from one part of memory to a non-overlapping area of memory, computing the checksum (Xor) of all the words copied.

Your program should consist of code that sets up a stack frame, invokes a function copy_block, and then halts. The function should be functionally equivalent to the C function copy_block shown in Figure 1. Test your program using the following three-element source and destination blocks:

```asm
.align   8
# Source   block
src:
          .quad  0x00a
          .quad  0x0b0
          .quad  0xc00

# Destination    block
dest:
          .quad  0x111
          .quad  0x222
          .quad  0x333
```

## 5 Part B

You will be working in directory sim/seq in this part.

Your task in Part B is to extend the SEQ processor to support the iaddq, described in Homework problems 4.51 and 4.52. To add this instruction, you will modify the file seq-full.hcl, which implements the version of SEQ described in the CS:APP3e textbook. In addition, it contains declarations of some constants that you will need for your solution.

Your HCL file must begin with a header comment containing the following information:

- Your name and ID.

- A description of the computations required for the iaddq instruction. Use the descriptions of irmovq and OPq in Figure 4.18 in the CS:APP3e text as a guide.

### Building and Testing Your Solution

Once you have finished modifying the seq-full.hcl file, then you will need to build a new instance of the SEQ simulator (ssim) based on this HCL file, and then test it:

- Building a new simulator. You can use make to build a new SEQ simulator:

```text
unix> make VERSION=full
```

This builds a version of ssim that uses the control logic you specified in seq-full.hcl. To save typing, you can assign VERSION=full in the Makefile.

- Testing your solution on a simple Y86-64 program. For your initial testing, we recommend running simple programs such as asumi.yo (testing iaddq) in TTY mode, comparing the results against the ISA simulation:

```text
unix> ./ssim -t ../y86-code/asumi.yo
```

If the ISA test fails, then you should debug your implementation by single stepping the simulator in GUI mode:

```text
unix> ./ssim -g ../y86-code/asumi.yo
```

- Retesting your solution using the benchmark programs. Once your simulator is able to correctly execute small programs, then you can automatically test it on the Y86-64 benchmark programs in ../y86-code:

```text
unix> (cd ../y86-code; make testssim)
```

This will run ssim on the benchmark programs and check for correctness by comparing the resulting processor state with the state from a high-level ISA simulation. Note that none of these programs test the added instructions. You are simply making sure that your solution did not inject errors for the original instructions. See file ../y86-code/README file for more details.

- Performing regression tests. Once you can execute the benchmark programs correctly, then you should run the extensive set of regression tests in ../ptest. To test everything except iaddq and leave:

```text
unix> (cd ../ptest; make SIM=../seq/ssim)
```

To test your implementation of iaddq:

```text
unix> (cd ../ptest; make SIM=../seq/ssim TFLAGS=-i)
```

For more information on the SEQ simulator refer to the handout CS:APP3e Guide to Y86-64 Processor Simulators (simguide.pdf).

```c
/*
   *  ncopy  -  copy  src  to  dst,  returning    number  of  positive   ints
   *  contained   in  src  array.
   * /
word_t   ncopy(word_t    *src,   word_t  *dst,   word_t   len)
{

        word_t   count  =  0;
        word_t   val;
        while   (len  > 0)  {
             val  =  *src++;
             *dst++   = val;

             if  (val  >  0)
                  count++;
             len--;
        }
        return   count;

}
```

*Figure 2: C version of the ncopy function. See sim/pipe/ncopy.c.*

## 6 Part C

You will be working in directory sim/pipe in this part.

The ncopy function in Figure 2 copies a len-element integer array src to a non-overlapping dst, returning a count of the number of positive integers contained in src. Figure 3 shows the baseline Y86-64 version of ncopy. The file pipe-full.hcl contains a copy of the HCL code for PIPE, along with a declaration of the constant value IIADDQ.

Your task in Part C is to modify ncopy.ys and pipe-full.hcl with the goal of making ncopy.ys run as fast as possible.

You will be handing in two files: pipe-full.hcl and ncopy.ys. Each file should begin with a header comment with the following information:

- Your name and ID.

- A high-level description of your code. In each case, describe how and why you modified your code.

### Coding Rules

You are free to make any modifications you wish, with the following constraints:

- Your ncopy.ys function must work for arbitrary array sizes. You might be tempted to hardwire your solution for 64-element arrays by simply coding 64 copy instructions, but this would be a bad idea because we will be grading your solution based on its performance on arbitrary arrays.

```asm
##################################################################
#  ncopy.ys   - Copy   a src  block   of len  words   to  dst.

#  Return  the  number   of  positive   words   (>0)  contained   in  src.
#
#  Include   your  name  and  ID  here.
#
#  Describe   how  and  why  you  modified   the  baseline   code.

#
##################################################################
#  Do not  modify   this  portion
#  Function   prologue.
#  %rdi  = src,   %rsi  = dst,   %rdx  = len
ncopy:

##################################################################
#  You  can  modify  this   portion
             #  Loop  header
             xorq  %rax,%rax
                                           #  count  =  0;
             andq  %rdx,%rdx
                                           #  len  <= 0?

             jle  Done
                                           #  if so,  goto   Done:
Loop:
             mrmovq   (%rdi),   %r10
                                           #  read  val  from  src...
             rmmovq   %r10,  (%rsi)
                                           #  ...and  store   it  to dst
             andq  %r10,   %r10
                                           #  val  <= 0?
             jle  Npos
                                           #  if so,  goto   Npos:

             irmovq   $1,  %r10
             addq  %r10,   %rax
                                           #  count++
Npos:
             irmovq   $1,  %r10
             subq  %r10,   %rdx
                                           #  len--
             irmovq   $8,  %r10

             addq  %r10,   %rdi
                                           #  src++
             addq  %r10,   %rsi
                                           #  dst++
             andq  %rdx,%rdx
                                           #  len  > 0?
             jg  Loop
                                           #  if so,  goto   Loop:
##################################################################
#  Do not  modify   the  following    section   of code

#  Function   epilogue.
Done:
             ret
##################################################################
#  Keep  the  following   label   at  the  end  of your   function
End:
```

*Figure 3: Baseline Y86-64 version of the ncopy function. See sim/pipe/ncopy.ys.*

- Your ncopy.ys function must run correctly with YIS. By correctly, we mean that it must correctly copy the src block and return (in %rax) the correct number of positive integers.

- The assembled version of your ncopy file must not be more than 1000 bytes long. You can check the length of any program with the ncopy function embedded using the provided script check-len.pl:

```text
unix> ./check-len.pl < ncopy.yo
```

- Your pipe-full.hcl implementation must pass the regression tests in ../y86-code and ../ptest (without the -i flag that tests iaddq).

Other than that, you are free to implement the iaddq instruction if you think that will help. You may make any semantics preserving transformations to the ncopy.ys function, such as reordering instructions, replacing groups of instructions with single instructions, deleting some instructions, and adding other instructions. You may find it useful to read about loop unrolling in Section 5.8 of CS:APP3e.

### Building and Running Your Solution

In order to test your solution, you will need to build a driver program that calls your ncopy function. We have provided you with the gen-driver.pl program that generates a driver program for arbitrary sized input arrays. For example, typing

```text
unix> make drivers
```

will construct the following two useful driver programs:

- sdriver.yo: A small driver program that tests an ncopy function on small arrays with 4 elements. If your solution is correct, then this program will halt with a value of 2 in register %rax after copying the src array.

- ldriver.yo: A large driver program that tests an ncopy function on larger arrays with 63 elements. If your solution is correct, then this program will halt with a value of 31 (0x1f) in register %rax after copying the src array.

Each time you modify your ncopy.ys program, you can rebuild the driver programs by typing

```text
unix> make drivers
```

Each time you modify your pipe-full.hcl file, you can rebuild the simulator by typing

```text
unix> make psim VERSION=full
```

If you want to rebuild the simulator and the driver programs, type

```text
unix> make VERSION=full
```

To test your solution in GUI mode on a small 4-element array, type

```text
unix> ./psim -g sdriver.yo
```

To test your solution on a larger 63-element array, type

```text
unix> ./psim -g ldriver.yo
```

Once your simulator correctly runs your version of ncopy.ys on these two block lengths, you will want to perform the following additional tests:

- Testing your driver files on the ISA simulator. Make sure that your ncopy.ys function works properly with YIS:

```text
unix> make drivers
unix> ../misc/yis sdriver.yo
```

- Testing your code on a range of block lengths with the ISA simulator. The Perl script correctness.pl generates driver files with block lengths from 0 up to some limit (default 65), plus some larger sizes. It simulates them (by default with YIS), and checks the results. It generates a report showing the status for each block length:

```text
unix> ./correctness.pl
```

This script generates test programs where the result count varies randomly from one run to another, and so it provides a more stringent test than the standard drivers.

If you get incorrect results for some length K, you can generate a driver file for that length that includes checking code, and where the result varies randomly:

```text
unix> ./gen-driver.pl -f ncopy.ys -n K -rc > driver.ys
unix> make driver.yo
unix> ../misc/yis driver.yo
```

The program will end with register %rax having the following value:

- `0xaaaa`: All tests pass.

- `0xbbbb`: Incorrect count

- `0xcccc`: Function ncopy is more than 1000 bytes long.

- `0xdddd`: Some of the source data was not copied to its destination.

- `0xeeee`: Some word just before or just after the destination region was corrupted.

- Testing your pipeline simulator on the benchmark programs. Once your simulator is able to correctly execute sdriver.ys and ldriver.ys, you should test it against the Y86-64 benchmark programs in ../y86-code:

```text
unix> (cd ../y86-code; make testpsim)
```

This will run psim on the benchmark programs and compare results with YIS.

- Testing your pipeline simulator with extensive regression tests. Once you can execute the benchmark programs correctly, then you should check it with the regression tests in ../ptest. For example, if your solution implements the iaddq instruction, then

```text
unix> (cd ../ptest; make SIM=../pipe/psim TFLAGS=-i)
```

- Testing your code on a range of block lengths with the pipeline simulator. Finally, you can run the same code tests on the pipeline simulator that you did earlier with the ISA simulator

```text
unix> ./correctness.pl -p
```

## 7 Evaluation

The lab is worth 190 points: 30 points for Part A, 60 points for Part B, and 100 points for Part C.

### Part A

Part A is worth 30 points, 10 points for each Y86-64 solution program. Each solution program will be evaluated for correctness, including proper handling of the stack and registers, as well as functional equivalence with the example C functions in examples.c.

The programs sum.ys and rsum.ys will be considered correct if the graders do not spot any errors in them, and their respective sum_list and rsum_list functions return the sum 0xcba in register %rax.

The program copy.ys will be considered correct if the graders do not spot any errors in them, and the copy_block function returns the sum 0xcba in register %rax, copies the three 64-bit values 0x00a, 0x0b, and 0xc to the 24 bytes beginning at address dest, and does not corrupt other memory locations.

### Part B

This part of the lab is worth 35 points:

- 10 points for your description of the computations required for the iaddq instruction.

- 10 points for passing the benchmark regression tests in y86-code, to verify that your simulator still correctly executes the benchmark suite.

- 15 points for passing the regression tests in ptest for iaddq.

### Part C

This part of the Lab is worth 100 points: You will not receive any credit if either your code for ncopy.ys or your modified simulator fails any of the tests described earlier.

- 20 points each for your descriptions in the headers of ncopy.ys and pipe-full.hcl and the quality of these implementations.

- 60 points for performance. To receive credit here, your solution must be correct, as defined earlier. That is, ncopy runs correctly with YIS, and pipe-full.hcl passes all tests in y86-code and ptest.

We will express the performance of your function in units of cycles per element (CPE). That is, if the simulated code requires C cycles to copy a block of N elements, then the CPE is $C/N$. The PIPE simulator displays the total number of cycles required to complete the program. The baseline version of the ncopy function running on the standard PIPE simulator with a large 63-element array requires 897 cycles to copy 63 elements, for a CPE of $897/63 = 14.24$.

Since some cycles are used to set up the call to ncopy and to set up the loop within ncopy, you will find that you will get different values of the CPE for different block lengths (generally the CPE will drop as N increases). We will therefore evaluate the performance of your function by computing the average of the CPEs for blocks ranging from 1 to 64 elements. You can use the Perl script benchmark.pl in the pipe directory to run simulations of your ncopy.ys code over a range of block lengths and compute the average CPE. Simply run the command

```text
unix> ./benchmark.pl
```

to see what happens. For example, the baseline version of the ncopy function has CPE values ranging between 29.00 and 14.27, with an average of 15.18. Note that this Perl script does not check for the correctness of the answer. Use the script correctness.pl for this.

You should be able to achieve an average CPE of less than 9.00. Our best version averages 7.48. If your average CPE is c, then your score S for this portion of the lab will be:

$$
S = \begin{cases}
0, & c > 10.5 \\
20 \cdot (10.5 - c), & 7.50 \le c \le 10.50 \\
60, & c < 7.50
\end{cases}
$$

By default, benchmark.pl and correctness.pl compile and test ncopy.ys. Use the -f argument to specify a different file name. The -h flag gives a complete list of the command line arguments.

## 8 Handin Instructions

> SITE-SPECIFIC: Insert a description that explains how students should hand in the three parts of the lab. Here is the description we use at CMU.

- You will be handing in three sets of files:

  - Part A: sum.ys, rsum.ys, and copy.ys.

  - Part B: seq-full.hcl.

  - Part C: ncopy.ys and pipe-full.hcl.

- Make sure you have included your name and ID in a comment at the top of each of your handin files.

- To handin your files for part X, go to your archlab-handout directory and type:

```text
unix> make handin-partX TEAM=teamname
```

where X is a, b, or c, and where teamname is your ID. For example, to handin Part A:

```text
unix> make handin-parta TEAM=teamname
```

- After the handin, if you discover a mistake and want to submit a revised copy, type

```text
unix> make handin-partX TEAM=teamname VERSION=2
```

Keep incrementing the version number with each submission.

- You can verify your handin by looking in

```text
CLASSDIR/archlab/handin-partX
```

You have list and insert permissions in this directory, but no read or write permissions.

## 9 Hints

- By design, both sdriver.yo and ldriver.yo are small enough to debug with in GUI mode. We find it easiest to debug in GUI mode, and suggest that you use it.

- If you running in GUI mode on a Unix server, make sure that you have initialized the DISPLAY environment variable:

```text
unix> setenv DISPLAY myhost.edu:0
```

- With some X servers, the "Program Code" window begins life as a closed icon when you run psim or ssim in GUI mode. Simply click on the icon to expand the window.

- With some Microsoft Windows-based X servers, the "Memory Contents" window will not automatically resize itself. You'll need to resize the window by hand.

- The psim and ssim simulators terminate with a segmentation fault if you ask them to execute a file that is not a valid Y86-64 object file.

---

# 中文译文

# Optimizing the Performance of a Pipelined Processor

CS 349，2015 年夏季  
布置时间：6 月 6 日，截止时间：6 月 21 日 11:59PM

Harry Bovik (bovik@cs.cmu.edu) 是本次实验的负责人。

## 1 引言

在本实验中，你将学习如何设计并实现一个 pipelined Y86-64 processor（流水线 Y86-64 处理器），并通过优化处理器本身以及一个基准程序来提升整体性能。你可以对基准程序进行任何保持语义不变的变换，也可以对流水线处理器本身做增强，或者两者同时进行。完成本实验后，你会对“代码与硬件之间如何相互作用、进而影响程序性能”有更深入的理解。

本实验分为三个部分，每个部分都有独立提交内容。Part A 中，你会编写一些简单的 Y86-64 程序，并熟悉 Y86-64 工具链；Part B 中，你会为 SEQ 模拟器扩展一条新指令；这两个部分都会为 Part C 做准备，而 Part C 才是本实验的核心：优化 Y86-64 基准程序以及处理器设计。

## 2 安排

本实验要求独立完成。

任何对作业的澄清和修订都会发布在课程网页上。

## 3 讲义文件说明

> SITE-SPECIFIC：在这里插入一段说明，解释学生应如何下载 `archlab-handout.tar` 文件。

1. 首先，把文件 `archlab-handout.tar` 复制到一个（受保护的）工作目录中。

1. 然后执行命令 `tar xvf archlab-handout.tar`。这会解压出 `README`、`Makefile`、`sim.tar`、`archlab.pdf` 和 `simguide.pdf` 等文件。

1. 接着执行 `tar xvf sim.tar`。这会创建目录 `sim`，其中包含你自己的 Y86-64 工具副本。后续的所有工作都将在该目录中完成。

1. 最后切换到 `sim` 目录并构建 Y86-64 工具：

```text
unix> cd sim
unix> make clean; make
```

## 4 Part A

本部分的工作目录是 `sim/misc`。

你的任务是编写并模拟运行三个 Y86-64 程序。这些程序的正确行为由 `examples.c` 中的 C 版本函数定义。请务必在每个程序开头的注释中写上你的姓名和 ID。测试方法是：先用 `YAS` 汇编程序进行汇编，再用指令集模拟器 `YIS` 执行。

在所有 Y86-64 函数中，你都应遵循 x86-64 的调用约定，包括参数传递、寄存器使用和栈使用规则。这也意味着：凡是你使用到的 callee-save 寄存器，都必须正确保存并恢复。

## sum.ys: Iteratively sum linked list elements

你需要编写一个 Y86-64 程序 `sum.ys`，以迭代方式对链表元素求和。程序应包含：设置栈结构的代码、调用函数的代码，以及最终 `halt`。其中的函数应是 `sum_list` 的 Y86-64 版本，功能上与 Figure 1 中的 C 版本等价。你可以使用下面这个三元素链表来测试：

```asm
# Sample   linked   list
.align   8
ele1:
          .quad  0x00a
          .quad  ele2
ele2:
          .quad  0x0b0
          .quad  ele3
ele3:
          .quad  0xc00
          .quad  0
```

Figure 1 中给出了参考 C 程序：

```c
/*  linked   list  element   */

typedef   struct   ELE  {
       long  val;
       struct   ELE  *next;
}  *list_ptr;
/*  sum_list   -  Sum  the  elements   of  a linked   list  */

long  sum_list(list_ptr      ls)
{
        long  val  =  0;
        while   (ls)  {
             val  +=  ls->val;
             ls  = ls->next;

        }
        return   val;
}
/*  rsum_list   -  Recursive   version   of  sum_list   */

long  rsum_list(list_ptr      ls)
{
        if  (!ls)
             return   0;
        else  {
             long  val  =  ls->val;

             long  rest   = rsum_list(ls->next);
             return   val  + rest;
        }
}
/*  copy_block    - Copy  src  to  dest  and  return   xor  checksum   of  src  */

long  copy_block(long     *src,   long  *dest,   long  len)
{
        long  result   =  0;
        while   (len  > 0)  {
             long  val  =  *src++;
             *dest++   =  val;

             result   ^=  val;
             len--;
        }
        return   result;
}
```

*Figure 1：Y86-64 解答函数对应的 C 版本，见 `sim/misc/examples.c`。*

## rsum.ys: Recursively sum linked list elements

你需要编写一个 Y86-64 程序 `rsum.ys`，以递归方式对链表元素求和。它与 `sum.ys` 类似，但必须调用一个递归求和的 `rsum_list` 函数，其行为应与 Figure 1 中的 C 版本 `rsum_list` 等价。测试时可以继续使用上面同样的三元素链表。

## copy.ys: Copy a source block to a destination block

你需要编写程序 `copy.ys`，把一块内存中的若干 machine words 复制到另一块不重叠的内存区域，并在复制过程中计算所有被复制字的 `Xor` 校验值。

程序应包含：设置栈帧、调用 `copy_block` 函数，以及最终 `halt`。其中函数应与 Figure 1 中的 `copy_block` C 版本功能等价。可以使用下面的三元素源块和目标块进行测试：

```asm
.align   8
# Source   block
src:
          .quad  0x00a
          .quad  0x0b0
          .quad  0xc00

# Destination    block
dest:
          .quad  0x111
          .quad  0x222
          .quad  0x333
```

## 5 Part B

本部分的工作目录是 `sim/seq`。

Part B 的任务是为 SEQ 处理器增加对 `iaddq` 指令的支持，这条指令在作业题 4.51 和 4.52 中出现过。为此，你需要修改文件 `seq-full.hcl`，它实现了 CS:APP3e 教材中描述的 SEQ 版本。此外，该文件中还声明了一些你会用到的常量。

你的 HCL 文件开头必须包含一个头部注释，其中包括以下信息：

- 你的姓名和 ID。
- 对 `iaddq` 指令所需计算过程的描述。你可以参考 CS:APP3e 中 Figure 4.18 对 `irmovq` 和 `OPq` 的说明方式。

## Building and Testing Your Solution

修改完 `seq-full.hcl` 之后，你需要基于它重新构建 SEQ 模拟器 `ssim`，然后进行测试：

- 构建新的模拟器。你可以用 `make` 构建一个新的 SEQ 模拟器：

```text
unix> make VERSION=full
```

这会构建一个使用你在 `seq-full.hcl` 中定义的控制逻辑的 `ssim` 版本。为了少打字，你也可以在 `Makefile` 中直接设置 `VERSION=full`。

- 在简单 Y86-64 程序上测试。我们建议先用一些简单程序（例如测试 `iaddq` 的 `asumi.yo`）在 TTY 模式下运行，并把结果与 ISA 模拟器进行对比：

```text
unix> ./ssim -t ../y86-code/asumi.yo
```

如果 ISA 测试失败，你应切换到 GUI 模式，通过单步执行来调试实现：

```text
unix> ./ssim -g ../y86-code/asumi.yo
```

- 用基准程序重新测试。当模拟器能够正确执行小程序后，你可以用 `../y86-code` 中的 Y86-64 基准程序来自动测试：

```text
unix> (cd ../y86-code; make testssim)
```

这会在这些基准程序上运行 `ssim`，并通过与高层 ISA 模拟状态比较来检查正确性。注意，这些程序本身并不会测试你新增的指令；它们的作用只是确保你的修改没有破坏原有指令行为。详细信息请查看 `../y86-code/README`。

- 运行回归测试。当你能够正确执行这些基准程序后，就应当运行 `../ptest` 中更全面的回归测试。若要测试除 `iaddq` 外的所有内容：

```text
unix> (cd ../ptest; make SIM=../seq/ssim)
```

若要专门测试你对 `iaddq` 的实现：

```text
unix> (cd ../ptest; make SIM=../seq/ssim TFLAGS=-i)
```

如需了解更多关于 SEQ 模拟器的信息，请参考讲义《CS:APP3e Guide to Y86-64 Processor Simulators》（`simguide.pdf`）。

Figure 2 中给出了 `ncopy` 的 C 版本：

```c
/*
   *  ncopy  -  copy  src  to  dst,  returning    number  of  positive   ints
   *  contained   in  src  array.
   * /
word_t   ncopy(word_t    *src,   word_t  *dst,   word_t   len)
{

        word_t   count  =  0;
        word_t   val;
        while   (len  > 0)  {
             val  =  *src++;
             *dst++   = val;

             if  (val  >  0)
                  count++;
             len--;
        }
        return   count;

}
```

*Figure 2：`ncopy` 函数的 C 版本，见 `sim/pipe/ncopy.c`。*

## 6 Part C

本部分的工作目录是 `sim/pipe`。

Figure 2 中的 `ncopy` 函数会把一个长度为 `len` 的整数数组 `src` 复制到一个不重叠的目标数组 `dst`，同时返回 `src` 中正整数的个数。Figure 3 给出了 `ncopy` 的基线 Y86-64 版本。文件 `pipe-full.hcl` 中则包含了 PIPE 的 HCL 代码副本，以及常量 `IIADDQ` 的声明。

Part C 的任务，是修改 `ncopy.ys` 和 `pipe-full.hcl`，目标是让 `ncopy.ys` 跑得尽可能快。

你需要提交两个文件：`pipe-full.hcl` 和 `ncopy.ys`。这两个文件都必须以头部注释开头，内容包括：

- 你的姓名和 ID。
- 对你代码的高层描述。说明你修改了哪些内容，以及为什么这么修改。

## Coding Rules

你可以进行任意修改，但必须满足以下限制：

- `ncopy.ys` 必须能够适用于任意数组大小。你也许会想把它写死成只适配 64 元素数组，例如直接写 64 次复制指令，但这是不允许的，因为评分时会用任意长度数组测试你的实现。

Figure 3 给出了基线 Y86-64 版本：

```asm
##################################################################
#  ncopy.ys   - Copy   a src  block   of len  words   to  dst.

#  Return  the  number   of  positive   words   (>0)  contained   in  src.
#
#  Include   your  name  and  ID  here.
#
#  Describe   how  and  why  you  modified   the  baseline   code.

#
##################################################################
#  Do not  modify   this  portion
#  Function   prologue.
#  %rdi  = src,   %rsi  = dst,   %rdx  = len
ncopy:

##################################################################
#  You  can  modify  this   portion
             #  Loop  header
             xorq  %rax,%rax
                                           #  count  =  0;
             andq  %rdx,%rdx
                                           #  len  <= 0?

             jle  Done
                                           #  if so,  goto   Done:
Loop:
             mrmovq   (%rdi),   %r10
                                           #  read  val  from  src...
             rmmovq   %r10,  (%rsi)
                                           #  ...and  store   it  to dst
             andq  %r10,   %r10
                                           #  val  <= 0?
             jle  Npos
                                           #  if so,  goto   Npos:

             irmovq   $1,  %r10
             addq  %r10,   %rax
                                           #  count++
Npos:
             irmovq   $1,  %r10
             subq  %r10,   %rdx
                                           #  len--
             irmovq   $8,  %r10

             addq  %r10,   %rdi
                                           #  src++
             addq  %r10,   %rsi
                                           #  dst++
             andq  %rdx,%rdx
                                           #  len  > 0?
             jg  Loop
                                           #  if so,  goto   Loop:
##################################################################
#  Do not  modify   the  following    section   of code

#  Function   epilogue.
Done:
             ret
##################################################################
#  Keep  the  following   label   at  the  end  of your   function
End:
```

*Figure 3：`ncopy` 函数的基线 Y86-64 版本，见 `sim/pipe/ncopy.ys`。*

- `ncopy.ys` 必须能在 `YIS` 下正确运行。所谓正确，是指它必须能正确复制 `src` 块，并在 `%rax` 中返回正确的正整数个数。

- 你汇编后的 `ncopy` 文件长度不能超过 1000 字节。可以使用提供的脚本 `check-len.pl` 来检查包含 `ncopy` 函数的任何程序长度：

```text
unix> ./check-len.pl < ncopy.yo
```

- `pipe-full.hcl` 的实现必须通过 `../y86-code` 和 `../ptest` 中的回归测试（这里的 `ptest` 指不带 `-i` 标志、也就是不测试 `iaddq` 的那一组测试）。

除此之外，你可以自由决定是否实现 `iaddq` 指令，只要你认为它有助于性能提升即可。你可以对 `ncopy.ys` 进行任何保持语义不变的变换，比如重排指令、用单条指令替代指令序列、删除某些指令、增加其他指令等。教材 CS:APP3e 第 5.8 节关于 loop unrolling（循环展开）的讨论可能会很有帮助。

## Building and Running Your Solution

为了测试你的实现，你需要先构建一个调用 `ncopy` 的驱动程序。我们提供了 `gen-driver.pl` 程序，它可以为任意长度输入数组生成对应驱动。例如，执行：

```text
unix> make drivers
```

会生成两个非常有用的驱动程序：

- `sdriver.yo`：一个小型驱动，用小数组（4 个元素）测试 `ncopy`。如果你的实现正确，那么程序在复制完 `src` 数组后，应以 `%rax = 2` 结束。

- `ldriver.yo`：一个大型驱动，用较大的数组（63 个元素）测试 `ncopy`。如果你的实现正确，那么程序结束时 `%rax` 应为 `31`（即 `0x1f`）。

每次你修改 `ncopy.ys` 后，都可以通过：

```text
unix> make drivers
```

来重新构建驱动程序。

每次你修改 `pipe-full.hcl` 后，都可以通过：

```text
unix> make psim VERSION=full
```

来重新构建模拟器。

如果你想同时重建模拟器和驱动程序，执行：

```text
unix> make VERSION=full
```

要在 GUI 模式下用小型 4 元素数组测试你的实现，执行：

```text
unix> ./psim -g sdriver.yo
```

要在较大的 63 元素数组上测试，执行：

```text
unix> ./psim -g ldriver.yo
```

当你的模拟器能够在这两个长度上正确运行你自己的 `ncopy.ys` 后，你还应该继续做以下附加测试：

- 在 ISA 模拟器上测试驱动文件，确认 `ncopy.ys` 与 `YIS` 协同工作正常：

```text
unix> make drivers
unix> ../misc/yis sdriver.yo
```

- 在 ISA 模拟器上测试一系列不同块长度。脚本 `correctness.pl` 会生成从 0 到某个上限（默认 65）的驱动文件，也会生成一些更大的长度，然后用 `YIS` 模拟并检查结果：

```text
unix> ./correctness.pl
```

该脚本生成的测试程序中，结果计数会在每次运行中随机变化，因此它比标准驱动更严格。

如果你在某个长度 `K` 上得到错误结果，可以生成一个包含检查逻辑、且结果随机变化的对应驱动：

```text
unix> ./gen-driver.pl -f ncopy.ys -n K -rc > driver.ys
unix> make driver.yo
unix> ../misc/yis driver.yo
```

程序结束时，`%rax` 可能具有以下值：

- `0xaaaa`：所有测试通过。
- `0xbbbb`：计数错误。
- `0xcccc`：`ncopy` 函数超过 1000 字节。
- `0xdddd`：有部分源数据没有被正确复制到目标位置。
- `0xeeee`：目标区域前后相邻位置有字被意外破坏。

- 在基准程序上测试流水线模拟器。当模拟器能够正确执行 `sdriver.ys` 和 `ldriver.ys` 后，你应在 `../y86-code` 中的 Y86-64 基准程序上进行测试：

```text
unix> (cd ../y86-code; make testpsim)
```

这会运行 `psim`，并把结果与 `YIS` 做比较。

- 使用更全面的回归测试检查流水线模拟器。例如，如果你的实现支持了 `iaddq`，则可以运行：

```text
unix> (cd ../ptest; make SIM=../pipe/psim TFLAGS=-i)
```

- 最后，在流水线模拟器上也运行与 ISA 模拟器相同的一组块长度测试：

```text
unix> ./correctness.pl -p
```

## 7 Evaluation

本实验总分 190 分：Part A 30 分，Part B 60 分，Part C 100 分。

## Part A

Part A 总值 30 分，三个 Y86-64 程序各 10 分。每个程序都会按正确性评分，包括栈与寄存器处理是否得当，以及是否与 `examples.c` 中的 C 函数功能等价。

如果 `sum.ys` 和 `rsum.ys` 中没有明显错误，并且对应的 `sum_list` 和 `rsum_list` 函数都能在 `%rax` 中返回和 `0xcba`，那么它们就会被视为正确。

如果 `copy.ys` 中没有明显错误，并且 `copy_block` 函数能在 `%rax` 中返回 `0xcba`，同时把 `0x00a`、`0x0b` 和 `0xc` 这三个 64 位值复制到以地址 `dest` 开始的 24 字节区域中，且不破坏其他内存位置，那么它就会被视为正确。

## Part B

本部分共 35 分：

- 10 分：对 `iaddq` 指令所需计算过程的描述。
- 10 分：通过 `y86-code` 中的基准回归测试，证明你的模拟器仍能正确执行原始基准套件。
- 15 分：通过 `ptest` 中关于 `iaddq` 的回归测试。

## Part C

本部分共 100 分。如果你的 `ncopy.ys` 或修改后的模拟器未通过前述任一测试，则本部分不得分。

- 各 20 分：`ncopy.ys` 与 `pipe-full.hcl` 的头部描述以及实现质量。
- 60 分：性能分。要想得到这部分分数，你的实现必须正确：`ncopy` 在 `YIS` 下运行正确，`pipe-full.hcl` 通过 `y86-code` 和 `ptest` 测试。

我们用 cycles per element（CPE）来衡量性能。也就是说，如果模拟代码复制一个包含 `N` 个元素的块共需要 `C` 个周期，那么 CPE 就是 `C/N`。PIPE 模拟器会显示程序执行所需的总周期数。基线版 `ncopy` 在标准 PIPE 模拟器上处理 63 元素数组时，总共需要 897 个周期，因此其 `CPE = 897/63 = 14.24`。

由于调用 `ncopy` 以及 `ncopy` 内部循环本身都会消耗固定开销，所以不同块长度下的 CPE 也会不同（通常 `N` 越大，CPE 越低）。因此，我们最终会取 1 到 64 元素这些块长度的平均 CPE 作为你的性能评价。你可以使用 `pipe` 目录中的 `benchmark.pl` 在一系列块长度上跑你的 `ncopy.ys` 并计算平均 CPE：

```text
unix> ./benchmark.pl
```

例如，基线版 `ncopy` 的 CPE 范围大约在 29.00 到 14.27 之间，平均值为 15.18。注意，`benchmark.pl` 不检查正确性；正确性应使用 `correctness.pl` 来检查。

你应该能够把平均 CPE 降到 9.00 以下。我们自己的最佳版本平均大约为 7.48。如果你的平均 CPE 为 `c`，那么这部分评分 `S` 为：

$$
S = \begin{cases}
0, & c > 10.5 \\
20 \cdot (10.5 - c), & 7.50 \le c \le 10.50 \\
60, & c < 7.50
\end{cases}
$$

默认情况下，`benchmark.pl` 和 `correctness.pl` 会编译并测试 `ncopy.ys`。你可以用 `-f` 指定其他文件名，用 `-h` 查看完整命令行参数列表。

## 8 Handin Instructions

> SITE-SPECIFIC：在这里插入一段说明，解释学生应如何提交这三个部分。这里给出的是 CMU 使用的说明。

- 你需要提交三组文件：

  - Part A：`sum.ys`、`rsum.ys` 和 `copy.ys`
  - Part B：`seq-full.hcl`
  - Part C：`ncopy.ys` 和 `pipe-full.hcl`

- 请确保每个提交文件的开头注释中都已经写上你的姓名和 ID。

- 要提交第 X 部分，请进入 `archlab-handout` 目录并输入：

```text
unix> make handin-partX TEAM=teamname
```

其中 `X` 为 `a`、`b` 或 `c`，而 `teamname` 是你的 ID。例如，要提交 Part A：

```text
unix> make handin-parta TEAM=teamname
```

- 如果提交后发现错误，并希望提交修订版，请输入：

```text
unix> make handin-partX TEAM=teamname VERSION=2
```

之后每次提交继续递增版本号即可。

- 你可以通过查看下面的目录来确认提交是否成功：

```text
CLASSDIR/archlab/handin-partX
```

你对该目录拥有 `list` 和 `insert` 权限，但没有 `read` 或 `write` 权限。

## 9 Hints

- `sdriver.yo` 和 `ldriver.yo` 的规模都足够小，非常适合在 GUI 模式下调试。我们自己也觉得 GUI 模式最好用，因此推荐你采用它。

- 如果你在 Unix 服务器上使用 GUI 模式，请确保已经正确设置 `DISPLAY` 环境变量：

```text
unix> setenv DISPLAY myhost.edu:0
```

- 在某些 X server 上，当你运行 `psim` 或 `ssim` 的 GUI 模式时，“Program Code” 窗口会以折叠图标形式出现。只需点击图标即可展开。

- 在某些基于 Microsoft Windows 的 X server 上，“Memory Contents” 窗口不会自动调整大小，你需要手工拖拽调整。

- 如果你让 `psim` 或 `ssim` 去执行一个并不是合法 Y86-64 对象文件的输入，它们会因 segmentation fault 而终止。
