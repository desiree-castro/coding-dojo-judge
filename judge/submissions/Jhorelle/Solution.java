import java.util.*;

public class Solution {

    private static final int MAX_N = 100000;      // 10^5
    private static final int MAX_RIDES = 30000;   // 3 * 10^4
    private static final int MAX_TIP = 100000;    // 10^5

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);

        if (!sc.hasNextInt()) {
            System.out.println("0");
            return;
        }
        int n = Integer.parseInt(sc.nextLine().trim());

        List<int[]> list = new ArrayList<>();
        
        while (sc.hasNextLine()) {
            String line = sc.nextLine().trim();
            if (line.isEmpty()) continue;
            
            String[] p = line.split("\\s+");
            if (p.length != 3) continue;

            int start = Integer.parseInt(p[0]);
            int end = Integer.parseInt(p[1]);
            int tip = Integer.parseInt(p[2]);

            list.add(new int[]{start, end, tip});
        }

        int[][] rides = list.toArray(new int[0][]);
        try {
            long result = new Solution().maxGrabEarnings(n, rides);
            System.out.println(result);
        } catch (Exception e) {
            System.out.println("0");
        }
    }

    public long maxGrabEarnings(int n, int[][] rides) {

        validateInputs(n, rides);
        Arrays.sort(rides, (a, b) -> a[1] - b[1]);

        int m = rides.length;
        long[] dp = new long[m + 1];

        for (int i = 1; i <= m; i++) {
            int start = rides[i - 1][0];
            int end = rides[i - 1][1];
            int tip = rides[i - 1][2];

            long profit = ((long) (end - start) * 100) + tip;

            int j = findLastNonConflict(rides, i - 1, start);

            dp[i] = Math.max(dp[i - 1], dp[j] + profit);
        }

        return dp[m];
    }

    private void validateInputs(int n, int[][] rides) {

        if (n < 1 || n > MAX_N)
            throw new IllegalArgumentException("n must be between 1 and " + MAX_N);

        if (rides == null)
            throw new IllegalArgumentException("rides cannot be null");

        if (rides.length < 1 || rides.length > MAX_RIDES)
            throw new IllegalArgumentException("rides length must be between 1 and " + MAX_RIDES);

        Set<String> seen = new HashSet<>();

        for (int i = 0; i < rides.length; i++) {

            if (rides[i] == null)
                throw new IllegalArgumentException("rides[" + i + "] cannot be null");

            if (rides[i].length != 3)
                throw new IllegalArgumentException("rides[" + i + "] must contain exactly 3 integers");

            int start = rides[i][0];
            int end = rides[i][1];
            int tip = rides[i][2];

            if (start < 1 || start >= end || end > n)
                throw new IllegalArgumentException("Invalid start/end at rides[" + i + "]");

            if (tip < 1 || tip > MAX_TIP)
                throw new IllegalArgumentException("Invalid tip at rides[" + i + "]");

            String key = start + "-" + end + "-" + tip;

            if (!seen.add(key))
                throw new IllegalArgumentException("Duplicate ride detected at index " + i);
        }
    }

    private int findLastNonConflict(int[][] rides, int right, int start) {
        int left = 0;
        int ans = 0;

        while (left <= right - 1) {
            int mid = (left + right - 1) / 2;

            if (rides[mid][1] <= start) {
                ans = mid + 1;
                left = mid + 1;
            } else {
                right = mid;
            }
        }

        return ans;
    }
}