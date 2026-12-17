# Run from the repository root. Optional argument sets the output directory.
library(ggplot2)

args <- commandArgs(trailingOnly = TRUE)
output_dir <- if (length(args)) args[[1]] else "results/final_r"
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

read_table <- function(path) {
  read.csv(path, fileEncoding = "UTF-8", check.names = FALSE)
}

write_table <- function(data, name) {
  write.csv(data, file.path(output_dir, name), row.names = FALSE)
}

save_plot <- function(plot, name) {
  ggsave(file.path(output_dir, name), plot, width = 9, height = 5, dpi = 200)
}

samples <- read_table("results/collated_stylometry/features_matrix_r.csv")
rhythm <- c("mean_clause_len", "sd_clause_len", "prop_len_4",
            "burstiness", "punct_per_100")
stopifnot(!anyDuplicated(samples$sample_id),
          setequal(samples$source_type, c("Human", "LLM")),
          all(vapply(samples[rhythm], function(x) all(is.finite(x)), logical(1))))

# Each human work and AI prompt contributes one mean to the binary tests.
units <- aggregate(samples[rhythm], samples[c("source_type", "group_id")], mean)
human_works <- aggregate(
  samples[samples$source_type == "Human", rhythm],
  samples[samples$source_type == "Human", c("group_id", "author_or_model")],
  mean
)
ai <- samples[samples$source_type == "LLM", ]
stopifnot(all(table(ai$group_id, ai$author_or_model) == 1L))
write_table(units, "rhythm_group_means.csv")

# Use the same work and prompt units as the author and AI comparisons.
human_profiles <- aggregate(human_works[rhythm], human_works["author_or_model"], median)
ai_profiles <- aggregate(ai[rhythm], ai["author_or_model"], median)
write_table(rbind(human_profiles, ai_profiles), "source_rhythm_medians.csv")

test_feature <- function(feature) {
  human <- units[units$source_type == "Human", feature]
  llm <- units[units$source_type == "LLM", feature]
  wilcoxon <- wilcox.test(human, llm, exact = FALSE)
  ks <- ks.test(human, llm)
  kruskal <- kruskal.test(human_works[[feature]], human_works$author_or_model)
  friedman <- friedman.test(ai[[feature]], ai$author_or_model, ai$group_id)
  data.frame(
    comparison = c("Human vs AI", "Human vs AI", "Human authors", "AI models"),
    feature = feature,
    method = c("Wilcoxon rank-sum", "Two-sample KS", "Kruskal-Wallis", "Friedman"),
    statistic = unname(c(wilcoxon$statistic, ks$statistic,
                         kruskal$statistic, friedman$statistic)),
    p_value = c(wilcoxon$p.value, ks$p.value, kruskal$p.value, friedman$p.value),
    human_median = c(rep(median(human), 2), NA, NA),
    ai_median = c(rep(median(llm), 2), NA, NA)
  )
}

tests <- do.call(rbind, lapply(rhythm, test_feature))
tests$p_holm <- ave(tests$p_value, tests$comparison,
                    FUN = function(p) p.adjust(p, method = "holm"))
write_table(tests, "stat_tests.csv")

distribution <- ggplot(samples, aes(author_or_model, mean_clause_len, fill = source_type)) +
  geom_boxplot(outlier.shape = NA) +
  geom_point(position = position_jitter(width = 0.15, seed = 42), alpha = 0.55) +
  coord_flip() +
  labs(x = "Author or model", y = "Mean characters per clause", fill = "Source") +
  theme_minimal()
save_plot(distribution, "clause_length_distribution.png")

feature_names <- names(samples)[match("section_ratio_1", names(samples)):
                                  match("func_總而言之_per100", names(samples))]
features <- samples[feature_names]
features <- features[vapply(features, function(x) sd(x) > 0, logical(1))]
pca <- prcomp(features, scale. = TRUE)
variance <- summary(pca)$importance["Proportion of Variance", ]
scores <- cbind(samples[c("sample_id", "author_or_model", "source_type")],
                as.data.frame(pca$x[, 1:2]))
write_table(scores, "pca_scores.csv")
write_table(data.frame(feature = rownames(pca$rotation), pca$rotation), "pca_loadings.csv")
write_table(data.frame(component = names(variance), proportion = unname(variance)),
            "pca_variance.csv")
pca_plot <- ggplot(scores, aes(PC1, PC2, color = author_or_model, shape = source_type)) +
  geom_point(alpha = 0.75) +
  labs(x = sprintf("PC1 (%.1f%%)", 100 * variance[1]),
       y = sprintf("PC2 (%.1f%%)", 100 * variance[2]),
       color = "Author or model", shape = "Source") +
  theme_minimal()
save_plot(pca_plot, "pca.png")

models <- c(authorship = "random_forest", llm_attribution = "random_forest",
            human_ai = "random_forest")
prediction_dirs <- c(authorship = "collated_authorship",
                     llm_attribution = "final_llm_attribution",
                     human_ai = "collated_human_ai")
for (task in names(models)) {
  path <- file.path("results", prediction_dirs[[task]], "model_predictions.csv")
  predictions <- read_table(path)
  selected <- predictions[predictions$model == models[[task]], ]
  classes <- sort(unique(selected$actual))
  stopifnot(nrow(selected) > 0, !anyDuplicated(selected$sample_id),
            all(selected$predicted %in% classes))
  counts <- as.data.frame(table(
    actual = factor(selected$actual, levels = rev(classes)),
    predicted = factor(selected$predicted, levels = classes)
  ))
  write_table(counts, paste0("confusion_", task, ".csv"))
  matrix_plot <- ggplot(counts, aes(predicted, actual, fill = Freq)) +
    geom_tile(color = "white") +
    geom_text(aes(label = Freq)) +
    scale_fill_gradient(low = "white", high = "#6098C0") +
    coord_equal() +
    labs(title = paste(task, models[[task]], sep = " / "),
         x = "Predicted label", y = "Actual label", fill = "Count") +
    theme_minimal()
  save_plot(matrix_plot, paste0("confusion_", task, ".png"))
}
