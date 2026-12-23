# Run from the repository root. Pass an output directory and optional plot font.
library(ggplot2)

args <- commandArgs(trailingOnly = TRUE)
output_dir <- if (length(args)) args[[1]] else "results/revised_r"
plot_font <- if (length(args) >= 2L) args[[2]] else "sans"
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

read_table <- function(path) {
  read.csv(path, fileEncoding = "UTF-8", check.names = FALSE)
}

write_table <- function(data, name) {
  write.csv(data, file.path(output_dir, name), row.names = FALSE, fileEncoding = "UTF-8")
}

save_plot <- function(plot, name) {
  device <- if (requireNamespace("ragg", quietly = TRUE)) ragg::agg_png else "png"
  ggsave(file.path(output_dir, name), plot, width = 9, height = 5, dpi = 150,
         device = device, bg = "white")
}

theme_set(theme_minimal(base_family = plot_font))
rhythm <- c("mean_section_length", "section_sd", "section_ratio_4",
            "burstiness", "punctuation_per_100")

add_punctuation <- function(rows) {
  punctuation <- startsWith(names(rows), "punct_")
  stopifnot(sum(punctuation) == 9L)
  rows$punctuation_per_100 <- rowSums(rows[punctuation])
  stopifnot(all(vapply(rows[rhythm], function(values) all(is.finite(values)), logical(1))))
  rows
}

rows_author <- add_punctuation(read_table("results/rq1_six_authors/features_matrix.csv"))
rows_ai <- add_punctuation(read_table("results/rq2_passages/up_to_three/features_matrix.csv"))
rows_internal <- add_punctuation(read_table("results/rq3_internal/central/features_matrix.csv"))
rows_external <- add_punctuation(read_table("results/rq3_external/features_matrix.csv"))
stopifnot(nrow(rows_author) == 253L, nrow(rows_ai) == 270L, nrow(rows_internal) == 180L,
          length(unique(rows_internal$doc_id)) == 180L,
          all(table(rows_internal$source_type) == 90L), nrow(rows_external) == 60L,
          !anyDuplicated(rows_author$sample_id), !anyDuplicated(rows_ai$sample_id))

author_works <- aggregate(rows_author[rhythm], rows_author[c("doc_id", "label")], mean)
ai_works <- aggregate(rows_ai[rhythm], rows_ai[c("doc_id", "group_id", "label")], mean)
stopifnot(nrow(author_works) == 90L, length(unique(author_works$label)) == 6L,
          all(table(author_works$label) == 15L), nrow(ai_works) == 90L,
          identical(dim(table(ai_works$group_id, ai_works$label)), c(30L, 3L)),
          all(table(ai_works$group_id, ai_works$label) == 1L))

human_internal <- rows_internal[rows_internal$source_type == "human", ]
ai_internal_rows <- rows_internal[rows_internal$source_type == "ai", ]
ai_internal <- aggregate(ai_internal_rows[rhythm], ai_internal_rows["group_id"], mean)
stopifnot(nrow(human_internal) == 90L, nrow(ai_internal) == 30L,
          all(table(ai_internal_rows$group_id, ai_internal_rows$label) == 1L),
          !anyDuplicated(rows_external[c("pair_id", "actual")]))
write_table(rbind(
  cbind(source_type = "human", unit_id = human_internal$doc_id, human_internal[rhythm]),
  cbind(source_type = "ai", unit_id = ai_internal$group_id, ai_internal[rhythm])
), "rhythm_group_means.csv")

external_human <- rows_external[rows_external$actual == "human", ]
external_ai <- rows_external[rows_external$actual == "ai", ]
stopifnot(nrow(external_human) == 30L, nrow(external_ai) == 30L,
          setequal(external_human$pair_id, external_ai$pair_id))
external_ai <- external_ai[match(external_human$pair_id, external_ai$pair_id), ]

test_row <- function(question, feature, method, test, n, other_n = NA_integer_,
                     human_median = NA_real_, ai_median = NA_real_,
                     paired_ai_minus_human = NA_real_) {
  data.frame(question, feature, method, n, other_n, statistic = unname(test$statistic),
             p_value = test$p.value, human_median, ai_median, paired_ai_minus_human)
}

test_feature <- function(feature) {
  human <- human_internal[[feature]]
  ai <- ai_internal[[feature]]
  held_human <- external_human[[feature]]
  held_ai <- external_ai[[feature]]
  rbind(
    test_row("rq1", feature, "Kruskal-Wallis",
             kruskal.test(author_works[[feature]], author_works$label), nrow(author_works)),
    test_row("rq2", feature, "Friedman",
             friedman.test(ai_works[[feature]], ai_works$label, ai_works$group_id), nrow(ai_internal)),
    test_row("rq3_internal", feature, "Wilcoxon rank-sum",
             wilcox.test(human, ai, exact = FALSE), length(human), length(ai), median(human), median(ai)),
    test_row("rq3_internal", feature, "Kolmogorov-Smirnov (permutation)",
             ks.test(human, ai, exact = FALSE, simulate.p.value = TRUE, B = 9999L),
             length(human), length(ai), median(human), median(ai)),
    test_row("rq3_external", feature, "Paired Wilcoxon signed-rank",
             wilcox.test(held_ai, held_human, paired = TRUE, exact = FALSE),
             length(held_human), length(held_ai), median(held_human), median(held_ai),
             median(held_ai - held_human))
  )
}

set.seed(42)
tests <- do.call(rbind, lapply(rhythm, test_feature))
tests$p_holm <- ave(tests$p_value, tests$question, FUN = function(p) p.adjust(p, method = "holm"))
write_table(tests, "stat_tests.csv")

profiles <- rbind(
  cbind(question = "rq1", aggregate(author_works[rhythm], author_works["label"], median)),
  cbind(question = "rq2", aggregate(ai_works[rhythm], ai_works["label"], median))
)
write_table(profiles, "source_rhythm_medians.csv")

distributions <- rbind(
  cbind(question = "Subquestion 1: one mean per work", author_works[c("label", rhythm)]),
  cbind(question = "Subquestion 2: one mean per response", ai_works[c("label", rhythm)])
)
distribution <- ggplot(distributions, aes(label, mean_section_length)) +
  geom_boxplot(fill = "#A4C4DA", outlier.shape = NA) +
  geom_point(position = position_jitter(width = 0.14, seed = 42), alpha = 0.5) +
  facet_wrap(~ question, scales = "free_x") +
  labs(x = NULL, y = "Mean effective characters per clause") +
  theme(axis.text.x = element_text(angle = 28, hjust = 1))
save_plot(distribution, "clause_length_distribution.png")

feature_names <- names(rows_internal)[match("section_ratio_1", names(rows_internal)):
                                         match("func_總而言之_per100", names(rows_internal))]
stopifnot(length(feature_names) == 33L)
features <- rows_internal[feature_names]
stopifnot(all(vapply(features, function(values) all(is.finite(values)), logical(1))))
features <- features[vapply(features, function(values) sd(values) > 0, logical(1))]
pca <- prcomp(features, scale. = TRUE)
variance <- summary(pca)$importance["Proportion of Variance", ]
scores <- cbind(rows_internal[c("sample_id", "label", "source_type")], as.data.frame(pca$x[, 1:2]))
write_table(scores, "pca_scores.csv")
write_table(data.frame(feature = rownames(pca$rotation), pca$rotation), "pca_loadings.csv")
write_table(data.frame(component = names(variance), proportion = unname(variance)), "pca_variance.csv")
save_plot(
  ggplot(scores, aes(PC1, PC2, colour = label, shape = source_type)) +
    geom_point(alpha = 0.75) +
    labs(x = sprintf("PC1 (%.1f%%)", 100 * variance[1]), y = sprintf("PC2 (%.1f%%)", 100 * variance[2]),
         colour = "Author or model", shape = "Source"),
  "pca.png"
)

prediction_files <- c(
  rq1 = "results/rq1_six_authors/model_predictions.csv",
  rq2 = "results/rq2_passages/up_to_three/document_predictions.csv",
  rq3_internal = "results/rq3_internal/central/model_predictions.csv",
  rq3_external = "results/rq3_external/model_predictions.csv",
  rq3_hc3 = "results/rq3_external_hc3/model_predictions.csv"
)
expected_n <- c(rq1 = 253L, rq2 = 90L, rq3_internal = 180L, rq3_external = 60L, rq3_hc3 = 334L)
plot_titles <- c(rq1 = "Six-author classification (passages)",
                 rq2 = "AI source classification (responses)",
                 rq3_internal = "Human vs AI (internal validation)",
                 rq3_external = "Human vs AI (matched essays)",
                 rq3_hc3 = "Human vs AI (HC3 psychology answers)")
classification <- lapply(names(prediction_files), function(task) {
  predictions <- read_table(prediction_files[[task]])
  if ("model" %in% names(predictions)) {
    predictions <- predictions[predictions$model == "random_forest", ]
  }
  classes <- sort(unique(predictions$actual))
  stopifnot(nrow(predictions) == expected_n[[task]], all(predictions$predicted %in% classes))
  counts <- as.data.frame(table(
    actual = factor(predictions$actual, levels = rev(classes)),
    predicted = factor(predictions$predicted, levels = classes)
  ))
  write_table(counts, paste0("confusion_", task, ".csv"))
  save_plot(
    ggplot(counts, aes(predicted, actual, fill = Freq)) +
      geom_tile(colour = "#64748B", linewidth = 0.45) + geom_text(aes(label = Freq), family = plot_font) +
      scale_fill_gradient(low = "#F0F5FA", high = "#6098C0") + coord_equal() +
      labs(title = plot_titles[[task]], x = "Predicted label", y = "Actual label", fill = "Count"),
    paste0("confusion_", task, ".png")
  )
  data.frame(task, total = nrow(predictions), correct = sum(predictions$actual == predictions$predicted),
             accuracy = mean(predictions$actual == predictions$predicted))
})
write_table(do.call(rbind, classification), "classification_check.csv")

pairs <- read_table("results/rq4_imitation/pair_predictions.csv")
exact_mcnemar <- function(rows, group) {
  general <- rows$general_predicted == "human"
  imitation <- rows$imitation_predicted == "human"
  toward_human <- sum(!general & imitation)
  toward_ai <- sum(general & !imitation)
  changed <- toward_human + toward_ai
  data.frame(group, pairs = nrow(rows), general_as_human = sum(general),
             imitation_as_human = sum(imitation), ai_to_human = toward_human, human_to_ai = toward_ai,
             difference = mean(imitation) - mean(general),
             exact_p = if (changed) binom.test(toward_human, changed, p = 0.5)$p.value else 1)
}
stopifnot(nrow(pairs) == 30L, !anyDuplicated(pairs$pair_id),
          all(table(pairs$source) == 10L))
kept <- pairs[pairs$prompt_compliance != "explicit_refusal_with_style_substitution", ]
stopifnot(nrow(kept) == 29L)
paired_results <- rbind(exact_mcnemar(pairs, "all"), exact_mcnemar(kept, "without_style_substitution"))
write_table(paired_results, "rq4_exact_mcnemar.csv")

switches <- as.data.frame(table(
  general = factor(pairs$general_predicted, levels = c("ai", "human")),
  imitation = factor(pairs$imitation_predicted, levels = c("ai", "human"))
))
save_plot(
  ggplot(switches, aes(imitation, general, fill = Freq)) +
    geom_tile(colour = "#64748B", linewidth = 0.45) + geom_text(aes(label = Freq), family = plot_font) +
    scale_fill_gradient(low = "#F0F5FA", high = "#6098C0") + coord_equal() +
    labs(x = "Imitation prompt", y = "General prompt", fill = "Pairs"),
  "rq4_paired_transitions.png"
)
