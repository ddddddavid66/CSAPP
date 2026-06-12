import edu.princeton.cs.algs4.StdOut;

public class HelloGoodbye {
    public static void main(String[] args) {
/**
 * 主方法，用于接收两个命令行参数并打印问候语和告别语
 * @param args 命令行参数数组，包含两个字符串元素
 */
        String name1 = args[0];
        // 从命令行参数中获取第一个名字
        String name2 = args[1];
        // 从命令行参数中获取第二个名字
        StdOut.println("Hello " + name1 + " and " + name2 + ".");
        // 打印包含两个名字的问候语
        StdOut.println("Goodbye " + name2 + " and " + name1 + ".");
        // 打印包含两个名字的告别语
    }
}
