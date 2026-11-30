# src/R/week13_stats_and_plots.R
# 第 13 週任務：計量風格特徵統計檢定與初版 ggplot2 分佈圖

library(ggplot2)
library(dplyr)
library(tidyr)

# 1. 讀取特徵矩陣
args <- commandArgs(trailingOnly = TRUE)
input_path <- if (length(args) >= 1) args[[1]] else "output/features_matrix.csv"
output_dir <- if (length(args) >= 2) args[[2]] else "output"
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)
df <- read.csv(input_path, stringsAsFactors = FALSE)
df$source_type <- factor(df$source_type, levels = c("Human", "LLM"))

# 2. 描述性統計摘要表（依 Human vs. LLM 分組）
summary_stats <- df %>%
  group_by(source_type) %>%
  summarise(
    樣本數 = n(),
    平均小節字數 = round(mean(mean_clause_len, na.rm = TRUE), 3),
    小節字數中位數 = round(median(mean_clause_len, na.rm = TRUE), 3),
    節奏變異度均值 = round(mean(burstiness, na.rm = TRUE), 3),
    四字短句比例均值 = round(mean(prop_len_4, na.rm = TRUE), 3),
    每百字標點數均值 = round(mean(punct_per_100, na.rm = TRUE), 3),
    .groups = "drop"
  )

print("=== Human vs. LLM 描述性統計摘要 ===")
print(summary_stats)
write.csv(summary_stats, file.path(output_dir, "week13_summary_stats.csv"), row.names = FALSE)

# 3. 統計假設檢定（針對偏態文本特徵採用無母數檢定）
if (length(unique(df$source_type)) == 2 && min(table(df$source_type)) >= 2) {
  w_len <- wilcox.test(mean_clause_len ~ source_type, data = df, exact = FALSE)
  ks_len <- ks.test(
    df$mean_clause_len[df$source_type == "Human"],
    df$mean_clause_len[df$source_type == "LLM"]
  )
  w_burst <- wilcox.test(burstiness ~ source_type, data = df, exact = FALSE)
  
  test_results <- data.frame(
    檢定項目 = c("平均小節字數 (Human vs LLM)", "小節字數分佈形狀 (Human vs LLM)", "句長節奏變異度 (Human vs LLM)"),
    統計方法 = c("Wilcoxon rank-sum test", "Two-sample KS test", "Wilcoxon rank-sum test"),
    統計量 = round(c(w_len$statistic, ks_len$statistic, w_burst$statistic), 4),
    p_value = round(c(w_len$p.value, ks_len$p.value, w_burst$p.value), 4)
  )
  print("=== 統計檢定結果 ===")
  print(test_results)
  write.csv(test_results, file.path(output_dir, "week13_stat_tests.csv"), row.names = FALSE)
}

# 4. 繪製初版 ggplot2 分佈圖

# 圖 1：各作家與 LLM 的「平均小節字數」箱型圖 + 散佈點
p1 <- ggplot(df, aes(x = reorder(author_or_model, mean_clause_len, FUN = median),
                     y = mean_clause_len, fill = source_type)) +
  geom_boxplot(alpha = 0.65, outlier.shape = NA, width = 0.5) +
  geom_jitter(width = 0.15, size = 2.5, alpha = 0.85) +
  coord_flip() +
  scale_fill_manual(values = c("Human" = "#2B6CB0", "LLM" = "#DD6B20")) +
  labs(
    title = "各人類作家與 LLM 模型之「平均小節字數」分佈比較",
    subtitle = "依中位數由短至長排列（點為單篇文章段落樣本）",
    x = "作家 / 大型語言模型",
    y = "平均小節字數 (字 / 小節)",
    fill = "來源類別"
  ) +
  theme_minimal(base_size = 12) +
  theme(legend.position = "top")

print(p1)
ggsave(file.path(output_dir, "fig1_clause_length_by_author.png"), plot = p1, width = 8, height = 5, dpi = 300)

# 圖 2：Human vs. LLM 的「句長節奏變異度 (Burstiness)」密度分佈圖
p2 <- ggplot(df, aes(x = burstiness, fill = source_type, color = source_type)) +
  geom_density(alpha = 0.35, linewidth = 1) +
  geom_rug(alpha = 0.7) +
  scale_fill_manual(values = c("Human" = "#2B6CB0", "LLM" = "#DD6B20")) +
  scale_color_manual(values = c("Human" = "#2B6CB0", "LLM" = "#DD6B20")) +
  labs(
    title = "人類作家與 LLM 之「相鄰小節字數變異度 (Burstiness)」密度分佈",
    subtitle = "數值越高代表長短句交錯越明顯；數值越低代表句長越均勻工整",
    x = "相鄰小節字數差平均值 (Burstiness)",
    y = "機率密度 (Density)",
    fill = "來源類別",
    color = "來源類別"
  ) +
  theme_minimal(base_size = 12) +
  theme(legend.position = "top")

print(p2)
ggsave(file.path(output_dir, "fig2_burstiness_density.png"), plot = p2, width = 8, height = 5, dpi = 300)