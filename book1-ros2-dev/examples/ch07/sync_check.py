MS = 1_000_000

def classroom():
    imu = [t * MS for t in (100, 110, 120, 130, 140, 150)]
    odom = [t * MS for t in (101, 121, 141)]
    return imu, odom

def offsets(imu, odom):
    for seq in (imu, odom):
        if not seq or any(b <= a for a, b in zip(seq, seq[1:])):
            raise ValueError("check timestamps")
    result = []
    for t in odom:
        best = min(imu, key=lambda s: (abs(s - t), s))
        result.append(best - t)
    return result

if __name__ == "__main__":
    imu, odom = classroom()
    delta = offsets(imu, odom)
    print(f"imu={len(imu)} odom={len(odom)} exact={delta.count(0)}")
    print("nearest_le_2ms=", sum(abs(d) <= 2 * MS for d in delta),
          sep="")
    print(f"delta_ms={min(delta)/MS:+.3f}..{max(delta)/MS:+.3f}")
