# The Attack Lab:         Understanding Buffer Overflow Bugs

15-213, Fall 20xx  
Assigned: Tue, Sept. 29

## 1 Introduction

This assignment involves generating a total of five attacks on two programs having different security vulnerabilities. Outcomes you will gain from this lab include:

- You will learn different ways that attackers can exploit security vulnerabilities when programs do not safeguard themselves well enough against buffer overflows.

- Through this, you will get a better understanding of how to write programs that are more secure, as well as some of the features provided by compilers and operating systems to make programs less vulnerable.

- You will gain a deeper understanding of the stack and parameter-passing mechanisms of x86-64 machine code.

- You will gain a deeper understanding of how x86-64 instructions are encoded.

- You will gain more experience with debugging tools such as GDB and OBJDUMP.

Note: In this lab, you will gain firsthand experience with methods used to exploit security weaknesses in operating systems and network servers. Our purpose is to help you learn about the runtime operation of programs and to understand the nature of these security weaknesses so that you can avoid them when you write system code. We do not condone the use of any other form of attack to gain unauthorized access to any system resources.

You will want to study Sections 3.10.3 and 3.10.4 of the CS:APP3e book as reference material for this lab.

## 2 Logistics

As usual, this is an individual project. You will generate attacks for target programs that are custom generated for you.

### 2.1 Getting Files

You can obtain your files by pointing your Web browser at:

```text
http://$Attacklab::SERVER_NAME:15513/
```

INSTRUCTOR: $Attacklab::SERVER_NAME is the machine that runs the attacklab servers. You define it in attacklab/Attacklab.pm and in attacklab/src/build/driverhdrs.h

The server will build your files and return them to your browser in a tar file called targetk.tar, where k is the unique number of your target programs.

Note: It takes a few seconds to build and download your target, so please be patient.

Save the target k .tar file in a (protected) Linux directory in which you plan to do your work. Then give the command: tar -xvf target k.tar. This will extract a directory targetk containing the files described below.

You should only download one set of files. If for some reason you download multiple targets, choose one target to work on and delete the rest.

Warning: If you expand your target k.tar on a PC, by using a utility such as Winzip, or letting your browser do the extraction, you'll risk resetting permission bits on the executable files.

The files in targetk include:

README.txt: A file describing the contents of the directory

ctarget: An executable program vulnerable to code-injection attacks

rtarget: An executable program vulnerable to return-oriented-programming attacks

cookie.txt: An 8-digit hex code that you will use as a unique identifier in your attacks.

farm.c: The source code of your target's "gadget farm," which you will use in generating return-oriented programming attacks.

hex2raw: A utility to generate attack strings.

In the following instructions, we will assume that you have copied the files to a protected local directory, and that you are executing the programs in that local directory.

### 2.2 Important Points

Here is a summary of some important rules regarding valid solutions for this lab. These points will not make much sense when you read this document for the first time. They are presented here as a central reference of rules once you get started.

- You must do the assignment on a machine that is similar to the one that generated your targets.

- Your solutions may not use attacks to circumvent the validation code in the programs. Specifically, any address you incorporate into an attack string for use by a ret instruction should be to one of the following destinations:

  - The addresses for functions touch1, touch2, or touch3.

  - The address of your injected code

  - The address of one of your gadgets from the gadget farm.

- You may only construct gadgets from file rtarget with addresses ranging between those for functions start_farm and end_farm.

## 3 Target Programs

Both CTARGET and RTARGET read strings from standard input. They do so with the function getbuf defined below:

```c
unsigned   getbuf()
{
       char  buf[BUFFER_SIZE];
       Gets(buf);
       return   1;
}
```

The function Gets is similar to the standard library function gets—it reads a string from standard input (terminated by '\n' or end-of-file) and stores it (along with a null terminator) at the specified destination. In this code, you can see that the destination is an array buf, declared as having BUFFER_SIZE bytes. At the time your targets were generated, BUFFER_SIZE was a compile-time constant specific to your version of the programs.

Functions Gets() and gets() have no way to determine whether their destination buffers are large enough to store the string they read. They simply copy sequences of bytes, possibly overrunning the bounds of the storage allocated at the destinations.

If the string typed by the user and read by getbuf is sufficiently short, it is clear that getbuf will return 1, as shown by the following execution examples:

```text
unix> ./ctarget
```

Cookie: 0x1a7dd803 Type string: Keep it short! No exploit. Getbuf returned 0x1 Normal return

Typically an error occurs if you type a long string:

```text
unix> ./ctarget
Cookie: 0x1a7dd803
Type string: This is not a very interesting string, but it has the property ...
Ouch!: You caused a segmentation fault!
Better luck next time
```

(Note that the value of the cookie shown will differ from yours.) Program RTARGET will have the same behavior. As the error message indicates, overrunning the buffer typically causes the program state to be corrupted, leading to a memory access error. Your task is to be more clever with the strings you feed

CTARGET and RTARGET so that they do more interesting things. These are called exploit strings.

Both CTARGET and RTARGET take several different command line arguments:

### -h: Print list of possible command line arguments

### -q: Don't send results to the grading server

### -i FILE: Supply input from a file, rather than from standard input

Your exploit strings will typically contain byte values that do not correspond to the ASCII values for printing characters. The program HEX2RAW will enable you to generate these raw strings. See Appendix A for more information on how to use HEX2RAW.

### Important points:

- Your exploit string must not contain byte value 0x0a at any intermediate position, since this is the ASCII code for newline ('\n'). When Gets encounters this byte, it will assume you intended to terminate the string.

- HEX 2 RAW expects two-digit hex values separated by one or more white spaces. So if you want to create a byte with a hex value of 0, you need to write it as 00. To create the word 0xdeadbeef you should pass "ef be ad de " to HEX 2RAW (note the reversal required for little-endian byte ordering).

When you have correctly solved one of the levels, your target program will automatically send a notification to the grading server. For example:

```text
unix> ./hex2raw < ctarget.l2.txt | ./ctarget
Cookie: 0x1a7dd803
Type string:Touch2!: You called touch2(0x1a7dd803)
Valid solution for level 2 with target ctarget
PASSED: Sent exploit string to server to be validated.
NICE JOB!
```

Phase Program Level Method Function Points 1 CTARGET 1 CI touch1 10 2 CTARGET 2 CI touch2 25 3 CTARGET 3 CI touch3 25 4 RTARGET 2 ROP touch2 35 5 RTARGET 3 ROP touch3 5 CI: Code injection ROP: Return-oriented programming

*Figure 1: Summary of attack lab phases*

The server will test your exploit string to make sure it really works, and it will update the Attacklab scoreboard page indicating that your userid (listed by your target number for anonymity) has completed this phase.

You can view the scoreboard by pointing your Web browser at

```text
http://$Attacklab::SERVER_NAME:15513/scoreboard
```

Unlike the Bomb Lab, there is no penalty for making mistakes in this lab. Feel free to fire away at CTARGET and RTARGET with any strings you like.

IMPORTANT NOTE: You can work on your solution on any Linux machine, but in order to submit your solution, you will need to be running on one of the following machines:

INSTRUCTOR: Insert the list of the legal domain names that you established in buflab/src/config.c.

*Figure 1 summarizes the five phases of the lab. As can be seen, the first three involve code-injection (CI) attacks on CTARGET, while the last two involve return-oriented-programming (ROP) attacks on RTARGET.*

## 4 Part I: Code Injection Attacks

For the first three phases, your exploit strings will attack CTARGET. This program is set up in a way that the stack positions will be consistent from one run to the next and so that data on the stack can be treated as executable code. These features make the program vulnerable to attacks where the exploit strings contain the byte encodings of executable code.

### 4.1 Level 1

For Phase 1, you will not inject new code. Instead, your exploit string will redirect the program to execute an existing procedure.

Function getbuf is called within CTARGET by a function test having the following C code:

```text
void  test()
{

       int  val;
       val  =  getbuf();
       printf("No    exploit.
                                 Getbuf   returned   0x%x\n",    val);
}
```

When getbuf executes its return statement (line 5 of getbuf), the program ordinarily resumes execution within function test (at line 5 of this function). We want to change this behavior. Within the file ctarget, there is code for a function touch1 having the following C representation:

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

Your task is to get CTARGET to execute the code for touch1 when getbuf executes its return statement, rather than returning to test. Note that your exploit string may also corrupt parts of the stack not directly related to this stage, but this will not cause a problem, since touch1 causes the program to exit directly.

### Some Advice:

- All the information you need to devise your exploit string for this level can be determined by examining a disassembled version of CTARGET. Use objdump -d to get this dissembled version.

- The idea is to position a byte representation of the starting address for touch1 so that the ret instruction at the end of the code for getbuf will transfer control to touch1.

- Be careful about byte ordering.

- You might want to use GDB to step the program through the last few instructions of getbuf to make sure it is doing the right thing.

- The placement of buf within the stack frame for getbuf depends on the value of compile-time constant BUFFER_SIZE, as well the allocation strategy used by GCC. You will need to examine the disassembled code to determine its position.

### 4.2 Level 2

Phase 2 involves injecting a small amount of code as part of your exploit string.

Within the file ctarget there is code for a function touch2 having the following C representation:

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

Your task is to get CTARGET to execute the code for touch2 rather than returning to test. In this case, however, you must make it appear to touch2 as if you have passed your cookie as its argument.

### Some Advice:

- You will want to position a byte representation of the address of your injected code in such a way that ret instruction at the end of the code for getbuf will transfer control to it.

- Recall that the first argument to a function is passed in register %rdi.

- Your injected code should set the register to your cookie, and then use a ret instruction to transfer control to the first instruction in touch2.

- Do not attempt to use jmp or call instructions in your exploit code. The encodings of destination addresses for these instructions are difficult to formulate. Use ret instructions for all transfers of control, even when you are not returning from a call.

- See the discussion in Appendix B on how to use tools to generate the byte-level representations of instruction sequences.

### 4.3 Level 3

Phase 3 also involves a code injection attack, but passing a string as argument.

Within the file ctarget there is code for functions hexmatch and touch3 having the following C representations:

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

Your task is to get CTARGET to execute the code for touch3 rather than returning to test. You must make it appear to touch3 as if you have passed a string representation of your cookie as its argument.

### Some Advice:

- You will need to include a string representation of your cookie in your exploit string. The string should consist of the eight hexadecimal digits (ordered from most to least significant) without a leading "0x."

- Recall that a string is represented in C as a sequence of bytes followed by a byte with value 0. Type "man ascii " on any Linux machine to see the byte representations of the characters you need.

- Your injected code should set register %rdi to the address of this string.

- When functions hexmatch and strncmp are called, they push data onto the stack, overwriting portions of memory that held the buffer used by getbuf. As a result, you will need to be careful where you place the string representation of your cookie.

## 5 Part II: Return-Oriented Programming

Performing code-injection attacks on program RTARGET is much more difficult than it is for CTARGET, because it uses two techniques to thwart such attacks:

- It uses randomization so that the stack positions differ from one run to another. This makes it impossible to determine where your injected code will be located.

- It marks the section of memory holding the stack as nonexecutable, so even if you could set the program counter to the start of your injected code, the program would fail with a segmentation fault.

Fortunately, clever people have devised strategies for getting useful things done in a program by executing existing code, rather than injecting new code. The most general form of this is referred to as return-oriented programming (ROP) [1, 2]. The strategy with ROP is to identify byte sequences within an existing program that consist of one or more instructions followed by the instruction ret. Such a segment is referred to as a

  

c3 Gadget 1 code

c3 Gadget 2 code

c3 Gadget n code

%rsp

Stack

*Figure 2: Setting up sequence of gadgets for execution. Byte value 0xc3 encodes the ret instruction.*

gadget. Figure 2 illustrates how the stack can be set up to execute a sequence of n gadgets. In this figure, the stack contains a sequence of gadget addresses. Each gadget consists of a series of instruction bytes, with the final one being 0xc3, encoding the ret instruction. When the program executes a ret instruction starting with this configuration, it will initiate a chain of gadget executions, with the ret instruction at the end of each gadget causing the program to jump to the beginning of the next.

A gadget can make use of code corresponding to assembly-language statements generated by the compiler, especially ones at the ends of functions. In practice, there may be some useful gadgets of this form, but not enough to implement many important operations. For example, it is highly unlikely that a compiled function would have popq %rdi as its last instruction before ret. Fortunately, with a byte-oriented instruction set, such as x86-64, a gadget can often be found by extracting patterns from other parts of the instruction byte sequence.

For example, one version of rtarget contains code generated for the following C function:

void setval_210(unsigned *p) { *p = 3347663060U; }

The chances of this function being useful for attacking a system seem pretty slim. But, the disassembled machine code for this function shows an interesting byte sequence:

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

The byte sequence 48 89 c7 encodes the instruction movq %rax, %rdi. (See Figure 3A for the encodings of useful movq instructions.) This sequence is followed by byte value c3, which encodes the ret instruction. The function starts at address 0x400f15, and the sequence starts on the fourth byte of the function. Thus, this code contains a gadget, having a starting address of 0x400f18, that will copy the 64-bit value in register %rax to register %rdi.

Your code for RTARGET contains a number of functions similar to the setval_210 function shown above in a region we refer to as the gadget farm. Your job will be to identify useful gadgets in the gadget farm and use these to perform attacks similar to those you did in Phases 2 and 3.

Important: The gadget farm is demarcated by functions start_farm and end_farm in your copy of rtarget. Do not attempt to construct gadgets from other portions of the program code.

### 5.1 Level 2

For Phase 4, you will repeat the attack of Phase 2, but do so on program RTARGET using gadgets from your gadget farm. You can construct your solution using gadgets consisting of the following instruction types, and using only the first eight x86-64 registers (%rax–%rdi).

movq: The codes for these are shown in Figure 3A.

popq: The codes for these are shown in Figure 3B.

ret: This instruction is encoded by the single byte 0xc3.

nop: This instruction (pronounced "no op," which is short for "no operation") is encoded by the single byte 0x90. Its only effect is to cause the program counter to be incremented by 1.

### Some Advice:

- All the gadgets you need can be found in the region of the code for rtarget demarcated by the functions start_farm and mid_farm.

- You can do this attack with just two gadgets.

- When a gadget uses a popq instruction, it will pop data from the stack. As a result, your exploit string will contain a combination of gadget addresses and data.

### 5.2 Level 3

Before you take on the Phase 5, pause to consider what you have accomplished so far. In Phases 2 and 3, you caused a program to execute machine code of your own design. If CTARGET had been a network server, you could have injected your own code into a distant machine. In Phase 4, you circumvented two of the main devices modern systems use to thwart buffer overflow attacks. Although you did not inject your own code, you were able inject a type of program that operates by stitching together sequences of existing code. You have also gotten 95/100 points for the lab. That's a good score. If you have other pressing obligations consider stopping right now.

Phase 5 requires you to do an ROP attack on RTARGET to invoke function touch3 with a pointer to a string representation of your cookie. That may not seem significantly more difficult than using an ROP attack to invoke touch2, except that we have made it so. Moreover, Phase 5 counts for only 5 points, which is not a true measure of the effort it will require. Think of it as more an extra credit problem for those who want to go beyond the normal expectations for the course.

A. Encodings of movq instructions

movq S, D Source Destination D S %rax %rcx %rdx %rbx %rsp %rbp %rsi %rdi %rax 48 89 c0 48 89 c1 48 89 c2 48 89 c3 48 89 c4 48 89 c5 48 89 c6 48 89 c7 %rcx 48 89 c8 48 89 c9 48 89 ca 48 89 cb 48 89 cc 48 89 cd 48 89 ce 48 89 cf %rdx 48 89 d0 48 89 d1 48 89 d2 48 89 d3 48 89 d4 48 89 d5 48 89 d6 48 89 d7 %rbx 48 89 d8 48 89 d9 48 89 da 48 89 db 48 89 dc 48 89 dd 48 89 de 48 89 df %rsp 48 89 e0 48 89 e1 48 89 e2 48 89 e3 48 89 e4 48 89 e5 48 89 e6 48 89 e7 %rbp 48 89 e8 48 89 e9 48 89 ea 48 89 eb 48 89 ec 48 89 ed 48 89 ee 48 89 ef %rsi 48 89 f0 48 89 f1 48 89 f2 48 89 f3 48 89 f4 48 89 f5 48 89 f6 48 89 f7 %rdi 48 89 f8 48 89 f9 48 89 fa 48 89 fb 48 89 fc 48 89 fd 48 89 fe 48 89 ff

B. Encodings of popq instructions

Operation Register R %rax %rcx %rdx %rbx %rsp %rbp %rsi %rdi popq R 58 59 5a 5b 5c 5d 5e 5f

C. Encodings of movl instructions

movl S, D Source Destination D S %eax %ecx %edx %ebx %esp %ebp %esi %edi %eax 89 c0 89 c1 89 c2 89 c3 89 c4 89 c5 89 c6 89 c7 %ecx 89 c8 89 c9 89 ca 89 cb 89 cc 89 cd 89 ce 89 cf %edx 89 d0 89 d1 89 d2 89 d3 89 d4 89 d5 89 d6 89 d7 %ebx 89 d8 89 d9 89 da 89 db 89 dc 89 dd 89 de 89 df %esp 89 e0 89 e1 89 e2 89 e3 89 e4 89 e5 89 e6 89 e7 %ebp 89 e8 89 e9 89 ea 89 eb 89 ec 89 ed 89 ee 89 ef %esi 89 f0 89 f1 89 f2 89 f3 89 f4 89 f5 89 f6 89 f7 %edi 89 f8 89 f9 89 fa 89 fb 89 fc 89 fd 89 fe 89 ff

D. Encodings of 2-byte functional nop instructions

Operation Register R %al %cl %dl %bl andb R, R 20 c0 20 c9 20 d2 20 db orb R, R 08 c0 08 c9 08 d2 08 db cmpb R, R 38 c0 38 c9 38 d2 38 db testb R, R 84 c0 84 c9 84 d2 84 db

*Figure 3: Byte encodings of instructions. All values are shown in hexadecimal.*

To solve Phase 5, you can use gadgets in the region of the code in rtarget demarcated by functions start_farm and end_farm. In addition to the gadgets used in Phase 4, this expanded farm includes the encodings of different movl instructions, as shown in Figure 3C. The byte sequences in this part of the farm also contain 2-byte instructions that serve as functional nops, i.e., they do not change any register or memory values. These include instructions, shown in Figure 3D, such as andb %al,%al, that operate on the low-order bytes of some of the registers but do not change their values.

### Some Advice:

- You'll want to review the effect a movl instruction has on the upper 4 bytes of a register, as is described on page 183 of the text.

- The official solution requires eight gadgets (not all of which are unique).

Good luck and have fun!

### A Using H EX 2 RAW

H EX2 RAW takes as input a hex-formatted string. In this format, each byte value is represented by two hex digits. For example, the string "012345" could be entered in hex format as "30 31 32 33 34 35 00 ." (Recall that the ASCII code for decimal digit x is 0x3x, and that the end of a string is indicated by a null byte.)

The hex characters you pass to HEX2RAW should be separated by whitespace (blanks or newlines). We recommend separating different parts of your exploit string with newlines while you're working on it.

HEX 2RAW supports C-style block comments, so you can mark off sections of your exploit string. For example:

```c
c7 c1  f0  11  40 00  /*  mov
                                       $0x40011f0,%rcx     */
```

Be sure to leave space around both the starting and ending comment strings ("/*", "*/"), so that the comments will be properly ignored.

If you generate a hex-formatted exploit string in the file exploit.txt, you can apply the raw string to

CTARGET or RTARGET in several different ways:

1. You can set up a series of pipes to pass the string through HEX2RAW.

```text
unix> cat exploit.txt | ./hex2raw | ./ctarget
```

1. You can store the raw string in a file and use I/O redirection:

```text
unix> ./hex2raw < exploit.txt > exploit-raw.txt
unix> ./ctarget < exploit-raw.txt
```

This approach can also be used when running from within GDB:

```text
unix> gdb ctarget
(gdb) run < exploit-raw.txt
```

1. You can store the raw string in a file and provide the file name as a command-line argument:

```text
unix> ./hex2raw < exploit.txt > exploit-raw.txt
unix> ./ctarget -i exploit-raw.txt
```

This approach also can be used when running from within GDB.

### B Generating Byte Codes

Using GCC as an assembler and OBJDUMP as a disassembler makes it convenient to generate the byte codes for instruction sequences. For example, suppose you write a file example.s containing the following assembly code:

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

The code can contain a mixture of instructions and data. Anything to the right of a '#' character is a comment.

You can now assemble and disassemble this file:

```text
unix> gcc -c example.s
unix> objdump -d example.o > example.d
```

The generated file example.d contains the following:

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

The lines at the bottom show the machine code generated from the assembly language instructions. Each line has a hexadecimal number on the left indicating the instruction's starting address (starting with 0), while

the hex digits after the ':' character indicate the byte codes for the instruction. Thus, we can see that the instruction push $0xABCDEF has hex-formatted byte code 68 ef cd ab 00.

From this file, you can get the byte sequence for the code:

```text
ef cd  ab  00  48 83  c0  11  89 c2
```

This string can then be passed through HEX2RAW to generate an input string for the target programs.. Alternatively, you can edit example.d to omit extraneous values and to contain C-style comments for readability, yielding:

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

This is also a valid input you can pass through HEX2RAW before sending to one of the target programs.

### References

[1] R. Roemer, E. Buchanan, H. Shacham, and S. Savage. Return-oriented programming: Systems, languages, and applications. ACM Transactions on Information System Security, 15(1):2:1–2:34, March 2012.

[2] E. J. Schwartz, T. Avgerinos, and D. Brumley. Q: Exploit hardening made easy. In USENIX Security Symposium, 2011.

---

# 中文译文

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
