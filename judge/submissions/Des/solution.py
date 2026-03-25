import sys, bisect

def maxEarnings(n, rides):
    # -----------------------------
    # Validate constraints
    # -----------------------------
    if not (1 <= n <= 100_000):
        raise ValueError(f"Illegal argument: n must be 1 ≤ n ≤ 100000, got {n}")

    if not (1 <= len(rides) <= 30_000):
        raise ValueError(
            f"Illegal argument: rides.length must be 1 ≤ len ≤ 30000, got {len(rides)}"
        )

    for idx, r in enumerate(rides):
        if len(r) != 3:
            raise ValueError(f"Illegal argument: ride[{idx}] must have length 3, got {r}")

        s, e, t = r

        if not (1 <= s < e <= n):
            raise ValueError(
                f"Illegal argument: ride[{idx}] start/end must satisfy 1 ≤ start < end ≤ n, got {r}"
            )

        if not (1 <= t <= 1050):
            raise ValueError(
                f"Illegal argument: ride[{idx}].tip must be 1 ≤ tip ≤ 1050, got tip={t}"
            )

        if t % 100 != 0:
            raise ValueError(
                f"Illegal argument: ride[{idx}].tip must be divisible by 100, got tip={t}"
            )
    
    seen = set()

    for idx, r in enumerate(rides):
        s, e, t = r

        key = (s, e, t)
        if key in seen:
            raise ValueError(f"Illegal argument: duplicate ride at index {idx}")
        seen.add(key)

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