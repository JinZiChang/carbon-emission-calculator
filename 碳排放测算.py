import pandas as pd
import matplotlib.pyplot as plt

# 中文字体设置（Windows 可换成 Microsoft YaHei）
plt.rcParams["font.sans-serif"] = ["Heiti TC", "PingFang SC", "Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# 碳排放因子（kg CO2 / 单位）
K_ELEC = 0.5810      # 电力
K_GAS  = 2.1650      # 天然气

# ============================================================
# 碳履约参数（对齐《银行业务实践实验报告》碳沙盘规则）
# ============================================================
K_PRICE   = 60.0    # 碳价：元/吨 CO2（沙盘政府指导价，可按需修改）
K_QUOTA   = 70.0    # 年度免费配额：吨 CO2（沙盘初始确权配额）
K_CCER    = 0.04    # CCER 抵消比例上限（报告：不超过排放量的 4%）

# 使用前请手动清理企业碳排放测算.csv，确保无空值、无负数


def main():
    """主程序：读取 → 计算 → 统计 → 绘图"""

    # 1. 读取数据（带异常处理）
    try:
        df = pd.read_csv("企业碳排放测算.csv", encoding="utf-8")
    except FileNotFoundError:
        print("错误：找不到「企业碳排放测算.csv」，请确认文件在同一目录下")
        return
    except Exception as e:
        print(f"读取文件出错：{e}")
        return

    # 2. 计算排放量
    df["电力排放_kg"]  = df["用电量_kWh"]  * K_ELEC
    df["燃气排放_kg"]  = df["燃气用量_m3"]  * K_GAS
    df["总排放_kg"]    = df["电力排放_kg"] + df["燃气排放_kg"]
    df["总排放_吨"]    = df["总排放_kg"] / 1000

    # 3. 汇总统计
    total_kg   = df["总排放_kg"].sum()
    total_elec = df["电力排放_kg"].sum()
    total_gas  = df["燃气排放_kg"].sum()

    if total_kg > 0:
        pct_elec = total_elec / total_kg * 100
        pct_gas  = total_gas  / total_kg * 100
    else:
        pct_elec = pct_gas = 0

    max_row = df.loc[df["总排放_kg"].idxmax()]
    min_row = df.loc[df["总排放_kg"].idxmin()]

    # 4. 打印结果
    print("=" * 60)
    print("              企业月度碳排放测算结果")
    print("=" * 60)
    cols = ["月份", "用电量_kWh", "燃气用量_m3", "电力排放_kg", "燃气排放_kg", "总排放_吨"]
    print(df[cols].to_string(index=False))
    print(f"\n{'=' * 60}")
    print(f"  全年总排放 ：{total_kg/1000:.2f} 吨 CO2")
    print(f"  月均排放   ：{total_kg/1000/12:.2f} 吨 CO2")
    print(f"  排放最高月 ：{max_row['月份']}（{max_row['总排放_kg']/1000:.2f} 吨）")
    print(f"  排放最低月 ：{min_row['月份']}（{min_row['总排放_kg']/1000:.2f} 吨）")
    print(f"  电力占比   ：{pct_elec:.1f}%")
    print(f"  燃气占比   ：{pct_gas:.1f}%")
    print(f"{'=' * 60}")

    # ============ 碳履约测算（对齐碳沙盘规则） ============
    emission = total_kg / 1000                     # 实际排放（吨）
    gap      = max(emission - K_QUOTA, 0)          # 配额缺口（排放 − 免费配额）
    ccer     = min(gap, emission * K_CCER)         # CCER 可抵消量（≤ 排放的 4%）
    to_buy   = max(gap - ccer, 0)                  # 需购买配额量
    buy_cost = to_buy * K_PRICE                    # 配额采购成本

    print(f"\n💰 碳履约测算（对齐碳沙盘规则）")
    print(f"  年度免费配额 ：{K_QUOTA:.2f} 吨（初始确权配额）")
    print(f"  实际排放     ：{emission:.2f} 吨")
    if gap > 0:
        print(f"  配额缺口     ：{gap:.2f} 吨（排放 − 免费配额）")
        print(f"  CCER 可抵消  ：{ccer:.2f} 吨（≤ 排放量 × {K_CCER*100:.0f}%）")
        print(f"  需购买配额   ：{to_buy:.2f} 吨")
        print(f"  配额采购成本 ：约 {buy_cost:,.0f} 元（政府指导价 {K_PRICE:.0f} 元/吨）")
        print(f"  ⚠️  提示：配额不足，建议提前采购，或搭配绿电、碳汇降低合规成本")
    else:
        print(f"  配额盈余     ：{K_QUOTA - emission:.2f} 吨（可结转或挂牌出售）")
        print(f"  无需购买配额，履约压力较小")

    # 5. 折线图
    plt.figure(figsize=(11, 5))
    months = df["月份"].tolist()
    plt.plot(months, df["电力排放_kg"], marker="o", label="电力排放 (kg CO2)", color="#E67E22")
    plt.plot(months, df["燃气排放_kg"], marker="s", label="燃气排放 (kg CO2)", color="#3498DB")
    plt.plot(months, df["总排放_kg"],   marker="D", label="总排放 (kg CO2)",   color="#2ECC71", linewidth=2)
    plt.title("月度碳排放趋势", fontsize=14, fontweight="bold")
    plt.xlabel("月份")
    plt.ylabel("碳排放量 (kg CO2)")
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.6)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("碳排放月度趋势图.png", dpi=200)
    plt.close()
    print("\n  ✅ 已保存：碳排放月度趋势图.png")

    # 6. 饼图
    plt.figure(figsize=(6, 6))
    plt.pie([total_elec, total_gas], labels=["电力排放", "燃气排放"],
            autopct="%1.1f%%", colors=["#E67E22", "#3498DB"],
            startangle=90, textprops={"fontsize": 12})
    plt.title("全年碳排放来源占比", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig("碳排放来源占比图.png", dpi=200)
    plt.close()
    print("  ✅ 已保存：碳排放来源占比图.png")

    print("\n✅ 程序运行完毕！")


if __name__ == "__main__":
    main()
