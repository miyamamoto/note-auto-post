"""
回収率評価基準の定義

競馬予想における回収率（ROI: Return on Investment）を評価するための基準
"""
from enum import Enum
from dataclasses import dataclass
from typing import Optional


class RecoveryRateLevel(Enum):
    """回収率のレベル分類"""

    EXCELLENT = "excellent"      # 優秀
    VERY_GOOD = "very_good"      # 非常に良好
    GOOD = "good"                # 良好
    FAIR = "fair"                # まずまず
    BREAK_EVEN = "break_even"    # トントン
    POOR = "poor"                # 不良
    VERY_POOR = "very_poor"      # 非常に不良
    CRITICAL = "critical"        # 危機的


@dataclass
class RecoveryRateEvaluation:
    """回収率評価結果"""

    rate: float                      # 回収率（%）
    level: RecoveryRateLevel         # 評価レベル
    label_ja: str                    # 日本語ラベル
    description: str                 # 説明
    color: str                       # 表示色（HTMLカラーコード）
    emoji: str                       # 表示用絵文字

    @property
    def is_profitable(self) -> bool:
        """利益が出ているか"""
        return self.rate >= 100.0

    @property
    def profit_loss_percentage(self) -> float:
        """損益率（%）"""
        return self.rate - 100.0


def evaluate_recovery_rate(rate: float) -> RecoveryRateEvaluation:
    """
    回収率を評価

    Args:
        rate: 回収率（%）例: 120.5 = 120.5%

    Returns:
        RecoveryRateEvaluation: 評価結果

    Examples:
        >>> result = evaluate_recovery_rate(150.0)
        >>> print(f"{result.label_ja}: {result.description}")
        優秀: 非常に高い回収率です

        >>> result = evaluate_recovery_rate(80.0)
        >>> print(f"{result.label_ja}: {result.description}")
        不良: 損失が大きいです
    """

    # 評価基準
    if rate >= 150.0:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.EXCELLENT,
            label_ja="優秀",
            description="非常に高い回収率です。素晴らしい予想精度です。",
            color="#00C851",  # 緑
            emoji="🎉"
        )

    elif rate >= 120.0:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.VERY_GOOD,
            label_ja="非常に良好",
            description="高い回収率です。優れた予想精度です。",
            color="#4CAF50",  # 明るい緑
            emoji="✨"
        )

    elif rate >= 105.0:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.GOOD,
            label_ja="良好",
            description="プラス収支を維持しています。良い予想精度です。",
            color="#8BC34A",  # 黄緑
            emoji="👍"
        )

    elif rate >= 100.0:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.FAIR,
            label_ja="まずまず",
            description="わずかにプラス収支です。継続的な改善が必要です。",
            color="#FFEB3B",  # 黄色
            emoji="😊"
        )

    elif rate >= 95.0:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.BREAK_EVEN,
            label_ja="トントン",
            description="ほぼ収支ゼロです。改善の余地があります。",
            color="#FFC107",  # オレンジ
            emoji="😐"
        )

    elif rate >= 80.0:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.POOR,
            label_ja="不良",
            description="損失が発生しています。予想方法の見直しが必要です。",
            color="#FF9800",  # 濃いオレンジ
            emoji="😟"
        )

    elif rate >= 60.0:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.VERY_POOR,
            label_ja="非常に不良",
            description="大きな損失が発生しています。抜本的な改善が必要です。",
            color="#FF5722",  # 赤オレンジ
            emoji="😰"
        )

    else:
        return RecoveryRateEvaluation(
            rate=rate,
            level=RecoveryRateLevel.CRITICAL,
            label_ja="危機的",
            description="極めて大きな損失です。予想システムの全面的な見直しが必要です。",
            color="#F44336",  # 赤
            emoji="🚨"
        )


def format_recovery_rate_report(rate: float, total_bet: int, total_return: int) -> str:
    """
    回収率レポートを整形

    Args:
        rate: 回収率（%）
        total_bet: 総投資額（円）
        total_return: 総払戻額（円）

    Returns:
        str: 整形されたレポート（Markdown形式）
    """
    evaluation = evaluate_recovery_rate(rate)
    profit_loss = total_return - total_bet

    report = f"""## 回収率評価

**{evaluation.emoji} {evaluation.label_ja}** ({evaluation.rate:.1f}%)

{evaluation.description}

### 収支詳細

- **回収率**: {evaluation.rate:.2f}%
- **損益率**: {evaluation.profit_loss_percentage:+.2f}%
- **総投資額**: ¥{total_bet:,}
- **総払戻額**: ¥{total_return:,}
- **損益**: {'+' if profit_loss >= 0 else ''}¥{profit_loss:,}

### 評価基準

| レベル | 回収率 | 評価 |
|--------|--------|------|
| 🎉 優秀 | 150%以上 | 非常に高い回収率 |
| ✨ 非常に良好 | 120%～150% | 高い回収率 |
| 👍 良好 | 105%～120% | プラス収支維持 |
| 😊 まずまず | 100%～105% | わずかにプラス |
| 😐 トントン | 95%～100% | ほぼ収支ゼロ |
| 😟 不良 | 80%～95% | 損失発生 |
| 😰 非常に不良 | 60%～80% | 大きな損失 |
| 🚨 危機的 | 60%未満 | 極めて大きな損失 |
"""

    return report


def get_evaluation_summary(rates: list[float]) -> dict:
    """
    複数の回収率から統計サマリーを取得

    Args:
        rates: 回収率のリスト

    Returns:
        dict: 統計サマリー
    """
    if not rates:
        return {}

    avg_rate = sum(rates) / len(rates)
    max_rate = max(rates)
    min_rate = min(rates)

    profitable_count = sum(1 for r in rates if r >= 100.0)
    profitable_ratio = (profitable_count / len(rates)) * 100

    avg_evaluation = evaluate_recovery_rate(avg_rate)

    return {
        'average_rate': avg_rate,
        'max_rate': max_rate,
        'min_rate': min_rate,
        'total_predictions': len(rates),
        'profitable_count': profitable_count,
        'profitable_ratio': profitable_ratio,
        'average_evaluation': avg_evaluation,
    }


# 使用例
if __name__ == "__main__":
    # テストケース
    test_cases = [
        (180.0, 100000, 180000),  # 優秀
        (125.0, 100000, 125000),  # 非常に良好
        (110.0, 100000, 110000),  # 良好
        (102.0, 100000, 102000),  # まずまず
        (98.0, 100000, 98000),    # トントン
        (85.0, 100000, 85000),    # 不良
        (70.0, 100000, 70000),    # 非常に不良
        (50.0, 100000, 50000),    # 危機的
    ]

    print("=" * 60)
    print("回収率評価基準テスト")
    print("=" * 60)

    for rate, bet, ret in test_cases:
        evaluation = evaluate_recovery_rate(rate)
        print(f"\n回収率: {rate}%")
        print(f"レベル: {evaluation.emoji} {evaluation.label_ja}")
        print(f"説明: {evaluation.description}")
        print(f"損益: {evaluation.profit_loss_percentage:+.1f}%")

    print("\n" + "=" * 60)
    print("レポート例")
    print("=" * 60)
    print()
    print(format_recovery_rate_report(125.5, 100000, 125500))

    # 統計サマリーの例
    print("\n" + "=" * 60)
    print("統計サマリー例")
    print("=" * 60)
    rates = [120.0, 105.0, 95.0, 110.0, 130.0]
    summary = get_evaluation_summary(rates)
    print(f"\n平均回収率: {summary['average_rate']:.1f}%")
    print(f"最高回収率: {summary['max_rate']:.1f}%")
    print(f"最低回収率: {summary['min_rate']:.1f}%")
    print(f"的中率: {summary['profitable_ratio']:.1f}% ({summary['profitable_count']}/{summary['total_predictions']})")
    print(f"総合評価: {summary['average_evaluation'].emoji} {summary['average_evaluation'].label_ja}")
