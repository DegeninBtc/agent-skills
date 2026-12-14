"""Compare token costs using explicit rates per million. No network or model defaults."""
import argparse
from decimal import Decimal, InvalidOperation, localcontext


def rates(value):
    try:
        n = Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("单价应为数字") from None
    if not n.is_finite() or n < 0:
        raise argparse.ArgumentTypeError("单价必须是有限非负数")
    return n


def main():
    parser = argparse.ArgumentParser(description="同一计费单位下逐请求估算。每百万单价按未缓存输入、缓存输入、输出排列。")
    for key in ("base", "long"):
        parser.add_argument("--" + key, type=rates, nargs=3, required=key == "base",
                            metavar=("INPUT", "CACHE", "OUTPUT"))
    parser.add_argument("--above", type=int, help="总输入严格超过此值后，整次使用 --long")
    parser.add_argument("--case", action="append", nargs=4, required=True,
                        metavar=("NAME", "TOTAL_IN", "CACHED_IN", "BILLED_OUT"),
                        help="每次请求一组，总输入已包含缓存部分，可重复")
    parser.add_argument("--observed", action="append", nargs=3, default=[],
                        metavar=("NAME", "CALLS", "PASSED_TASKS"),
                        help="同一方案每次用量相同时，补充含重试的调用数和通过验收的独立任务数")
    args = parser.parse_args()
    if (args.long is None) != (args.above is None) or (args.above is not None and args.above < 0):
        parser.error("--long 需要和非负整数 --above 一起使用")
    rows = {}
    for label, *values in args.case:
        if label in rows:
            parser.error(f"请使用不同的方案名，重复项为 {label}")
        try:
            total, cached, output = map(int, values)
        except ValueError:
            parser.error("token 数须为整数")
        if not (0 <= cached <= total and output >= 0):
            parser.error("token 数不能为负，缓存输入不能大于总输入")
        high = args.above is not None and total > args.above
        tariff = args.long if high else args.base
        parts = [n * rate / 1_000_000 for n, rate in zip((total-cached, cached, output), tariff)]
        rows[label] = ("long" if high else "base", *parts, sum(parts))
    summary = {}
    for label, count, passed in args.observed:
        if label not in rows or label in summary:
            parser.error(f"--observed 中的方案名不存在或重复 {label}")
        try:
            count, passed = int(count), int(passed)
        except ValueError:
            parser.error("调用数和通过数须为整数")
        if not 0 <= passed <= count or count == 0:
            parser.error("调用数须为正，通过数须在零到调用数之间")
        cost = rows[label][-1]*count
        per_pass = format(cost/passed, ".10g") if passed else "无通过任务"
        summary[label] = (count, passed, format(cost, "f"), per_pass)
    baseline = next(iter(rows.values()))[-1]
    print("请求\t档位\t未缓存输入费用\t缓存输入费用\t输出费用\t总费用\t较首项增减")
    for name, (tier, *charges) in rows.items():
        print(name, tier, *(format(x, "f") for x in charges),
              format(charges[-1] - baseline, "+f"), sep="\t")
    if summary:
        print("方案\t总调用数\t通过任务数\t累计费用\t每个通过任务费用")
        for name, result in summary.items():
            print(name, *result, sep="\t")


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 40
        main()
