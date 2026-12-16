# Run after final_stats_and_plots.R. Supply its output directory as argument 1.
args <- commandArgs(trailingOnly = TRUE)
output_dir <- if (length(args)) args[[1]] else "results/final_r"
units <- read.csv(file.path(output_dir, "rhythm_group_means.csv"))
tests <- read.csv(file.path(output_dir, "stat_tests.csv"))
wilcoxon <- subset(tests, comparison == "Human vs AI" & method == "Wilcoxon rank-sum")

effects <- lapply(wilcoxon$feature, function(feature) {
  human <- units[units$source_type == "Human", feature]
  ai <- units[units$source_type == "LLM", feature]
  stopifnot(length(human) > 0, length(ai) > 0, all(is.finite(c(human, ai))))
  comparisons <- outer(human, ai, "-")
  dominance <- mean(comparisons > 0) + 0.5 * mean(comparisons == 0)
  test <- wilcoxon[wilcoxon$feature == feature, ]
  stopifnot(isTRUE(all.equal(dominance, test$statistic / length(comparisons))))
  data.frame(
    feature = feature,
    human_units = length(human),
    ai_units = length(ai),
    human_median = median(human),
    ai_median = median(ai),
    median_difference_human_minus_ai = median(human) - median(ai),
    rank_biserial_human_minus_ai = 2 * dominance - 1,
    p_holm = test$p_holm
  )
})
result <- do.call(rbind, effects)
write.csv(result, file.path(output_dir, "rhythm_effect_sizes.csv"), row.names = FALSE)
print(result, row.names = FALSE)
