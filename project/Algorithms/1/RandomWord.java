import edu.princeton.cs.algs4.StdIn;
import edu.princeton.cs.algs4.StdOut;
import edu.princeton.cs.algs4.StdRandom;

public class RandomWord {
    public static void main(String[] args) {
        String champion = "";
        int cnt = 1;
        while (!StdIn.isEmpty()) {
           String str = StdIn.readString();
           if(StdRandom.bernoulli(1.0 / cnt)){
               champion = str;
           }
           cnt++;
        }
        StdOut.println(champion);
    }
}
