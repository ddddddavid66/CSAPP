# Data Lab：位操作

15-213，20xx 年秋季  
布置时间：8 月 30 日，截止时间：9 月 12 日（周三）11:59PM

Harry Bovik (bovik@cs.cmu.edu) 是本次作业的负责人。

### 1 引言

本次作业的目的是让你更熟悉整数和浮点数在 bit-level（位级别）上的表示形式。你将通过解决一系列编程“谜题”来达到这个目标。虽然很多谜题看起来有些人为，但在解决它们的过程中，你会明显更加关注 bits（位）本身。

### 2 安排

这是一个个人项目。所有提交都通过电子方式完成。相关澄清和修正会发布在课程网页上。

### 3 讲义文件说明

> SITE-SPECIFIC：在这里插入一段说明，解释教师会如何把 `datalab-handout.tar` 发给学生。

首先，把 `datalab-handout.tar` 复制到 Linux 机器上的一个受保护目录中，并准备在该目录中完成实验。然后执行：

```text
unix> tar xvf datalab-handout.tar.
```

这会在目录中解压出若干文件。你唯一需要修改和提交的文件是 `bits.c`。

`bits.c` 为 13 个编程谜题中的每一个都提供了一个函数骨架。你的任务是把这些函数补全。对于整数类谜题，你只能使用 straightline code（不能写循环和条件分支），并且只能使用有限数量的 C 算术与逻辑运算符。具体允许的 8 个运算符是：

`! ˜ & ^ | + << >>`

其中有少数函数还会进一步缩小这个可用集合。另外，你不能使用长度超过 8 bits 的常量。详细规则以及推荐编码风格，请查看 `bits.c` 中的注释。

### 4 谜题说明

这一节介绍你将在 `bits.c` 中完成的谜题。

表 1 大致按难度从低到高列出了这些谜题。`Rating` 字段表示题目的难度等级（也就是分值），`Max ops` 表示该函数允许使用的最大运算符个数。关于各函数目标行为的更多细节，请查看 `bits.c` 中的注释。你也可以参考 `tests.c` 中的测试函数，它们作为参考实现描述了正确行为，但它们本身并不满足你需要遵守的编码规则。

这些谜题包括：

- `bitXor(x,y)`：只使用 `&` 和 `˜` 实现 `x || y`
- `tmin()`：返回最小的 two's complement（补码）整数
- `isTmax(x)`：仅当 `x` 是最大的补码整数时返回真
- `allOddBits(x)`：仅当 `x` 中所有奇数编号位都为 1 时返回真
- `negate(x)`：返回 `-x`
- `isAsciDigit(x)`：判断 `0x30 ≤ x ≤ 0x39`
- `conditional`：实现与 `x ? y : z` 相同的行为
- `isLessOrEqual(x, y)`：若 `x ≤ y` 则返回真
- `logicalNeg(x)`：在不使用 `!` 运算符的情况下实现逻辑非
- `howManyBits(x)`：求使用补码表示 `x` 所需的最少位数
- `floatScale2(uf)`：返回 `2*f` 的 bit-level 等价表示
- `floatFloat2Int(uf)`：返回 `(int)f` 的 bit-level 等价表示
- `floatPower2(x)`：返回 `2.0^x` 的 bit-level 等价表示

对于 floating-point（浮点）类谜题，值 `f` 表示与无符号整数 `uf` 具有相同比特表示的浮点数。

对于浮点谜题，你需要实现一些常见的 single-precision floating-point（单精度浮点）操作。在这些题目中，你可以使用标准控制结构（条件、循环），也可以使用 `int` 和 `unsigned` 数据类型，以及任意无符号常量和整数常量。但你不能使用 `union`、`struct` 或数组。最重要的是，你不能使用任何浮点数据类型、浮点常量或浮点运算。相反，所有浮点操作数都会以 `unsigned` 类型传入函数，返回值也必须是 `unsigned` 类型。你的代码应当通过 bit manipulations（位操作）来实现指定的浮点行为。

随包提供的 `fshow` 程序有助于你理解浮点数结构。要编译 `fshow`，进入 handout 目录并输入：

```text
unix> make
```

你可以用 `fshow` 查看某个任意比特模式表示成浮点数后的值：

```text
unix> ./fshow 2080374784
```

`Floating point value 2.658455992e+36 Bit Representation 0x7c000000, sign = 0, exponent = f8, fraction = 000000 Normalized. 1.0000000000 X 2^(121)`

你也可以把十六进制数或浮点值传给 `fshow`，它会帮助你解析相应的比特结构。

### 5 评分

你的总分满分为 67 分，分布如下：

- 36 分 Correctness（正确性）
- 26 分 Performance（性能）
- 5 分 Style（代码风格）

Correctness 分：所有谜题按难度等级加权后总共 36 分。我们会使用下一节介绍的 `btest` 程序来评测。如果某一题通过了 `btest` 的全部测试，你就能拿到该题全部分数，否则该题不得分。

Performance 分：我们首先关心的是你是否能写出正确答案，但也希望你逐渐养成“代码尽可能短小而直接”的意识。另外，有些题可以用 brute force（暴力方法）做出来，但我们更希望你写得聪明一些。因此，每个函数都有限定的最大运算符数量。这个上限其实相当宽松，主要只是为了挡住那些明显低效的解法。每个满足运算符上限且实现正确的函数可以额外得到 2 分。

Style 分：另外还有 5 分用于主观评价你的解法风格与注释质量。代码应尽量清晰、直接；注释应有信息量，但不需要过度冗长。

### 自动评分你的作业

在 handout 目录中，我们已经提供了一些自动评分工具——`btest`、`dlc` 和 `driver.pl`——帮助你检查自己的实现。

- `btest`：检查 `bits.c` 中函数的功能正确性。编译并运行它的方法如下：

```text
unix> make
unix> ./btest
```

注意，每次你修改 `bits.c` 后，都必须重新构建 `btest`。

按函数逐个完成、逐个测试会很有帮助。你可以用 `-f` 参数让 `btest` 只测试单个函数：

```text
unix> ./btest -f bitXor
```

也可以通过 `-1`、`-2` 和 `-3` 参数传入特定函数参数：

```text
unix> ./btest -f bitXor -1 4 -2 5
```

关于 `btest` 的使用说明，请查看 `README` 文件。

- `dlc`：这是 MIT CILK 小组修改过的一个 ANSI C 编译器版本，可用于检查你的代码是否满足各谜题的编码规则。常见用法是：

```text
unix> ./dlc bits.c
```

如果没有问题，它会安静运行；一旦发现非法运算符、运算符过多，或者整数谜题中出现了非 straightline code，它就会报错。若加上 `-e` 选项：

```text
unix> ./dlc -e bits.c
```

它会打印每个函数使用的运算符数量。输入 `./dlc -help` 可以查看完整命令行选项。

- `driver.pl`：该驱动程序综合使用 `btest` 与 `dlc` 来计算你解法的 correctness 分和 performance 分。它不接受任何参数：

```text
unix> ./driver.pl
```

教师会使用 `driver.pl` 来评估你的最终解答。

### 6 提交说明

> SITE-SPECIFIC：在这里插入一段说明，告诉学生在你们学校应如何提交自己的 `bits.c` 解答文件。

### 7 建议

- 不要在 `bits.c` 中包含 `<stdio.h>` 头文件，因为这会让 `dlc` 混淆，并导致一些不太直观的错误信息。即使不包含这个头文件，你仍然可以在调试时使用 `printf`；虽然 `gcc` 会发出警告，但它是可以忽略的。

- `dlc` 对 C 声明位置的要求比 `gcc` 或 C++ 更严格。特别地，在一个由大括号包围的 block 中，所有变量声明都必须出现在任何非声明语句之前。比如下面这段代码就会被它判错：

`int foo(int x) { int a = x; a *= 3; /* Statement that is not a declaration */ int b = a; /* ERROR: Declaration not allowed here */ }`

### 8 “Beat the Prof” 竞赛

为了增加趣味性，我们还提供了一个可选的 `"Beat the Prof"` 竞赛，让你可以和其他同学以及教师比拼，看谁能用最少的运算符解出这些 Data Lab 谜题。如果你在某个谜题上达到了或超过了教师的运算符数量，那么你就是赢家。

要提交你的竞赛成绩，请输入：

```text
unix> ./driver.pl -u ''Your Nickname''
```

昵称长度最多 35 个字符，可以包含字母数字、撇号、逗号、句点、短横线、下划线和 `&`。你可以随时反复提交。系统会在实时更新的 scoreboard 中显示你最新一次提交的结果，并且只用你的昵称标识。你可以在浏览器中访问下面的地址查看 scoreboard：

`http://$SERVER_NAME:$REQUESTD_PORT`

> SITE-SPECIFIC：请把 `$SERVER_NAME` 和 `$REQUESTD_PORT` 替换为你在 `./contest/Contest.pm` 中设置的值。
