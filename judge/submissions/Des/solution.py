import sys, bisect

def maxEarnings(n, rides):
    rides.sort(key=lambda x: x[1])
    ends = [r[1] for r in rides]
    dp = [0] * (len(rides) + 1)

    for i in range(1, len(rides) + 1):
        s, e, t = rides[i - 1]
        profit = (e - s) * 100 + t

        j = bisect.bisect_right(ends, s)
        dp[i] = max(dp[i - 1], dp[j] + profit)

    return dp[-1]


def main():
    data = sys.stdin.read().strip().split()
    if not data:
        print("")
        return

    n = int(data[0])
    nums = list(map(int, data[1:]))
    rides = []

    for i in range(0, len(nums), 3):
        rides.append([nums[i], nums[i+1], nums[i+2]])

    print(maxEarnings(n, rides))


if __name__ == "__main__":
    main()