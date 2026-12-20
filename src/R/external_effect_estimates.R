# Run from the repository root. Optionally pass an output CSV path.
args <- commandArgs(trailingOnly = TRUE)
output <- if (length(args)) args[[1L]] else "results/revised_r_external_effects.csv"
dir.create(dirname(output), recursive = TRUE, showWarnings = FALSE)

rows <- read.csv("results/rq3_external/features_matrix.csv", check.names = FALSE)
published <- read.csv("results/revised_r/stat_tests.csv", check.names = FALSE)
external_tests <- subset(published, question == "rq3_external")

punctuation <- startsWith(names(rows), "punct_")
stopifnot(sum(punctuation) == 9L)
rows$punctuation_per_100 <- rowSums(rows[punctuation])
human <- subset(rows, actual == "human")
ai <- subset(rows, actual == "ai")
stopifnot(nrow(human) == 30L, nrow(ai) == 30L,
          !anyDuplicated(human$pair_id), !anyDuplicated(ai$pair_id),
          setequal(human$pair_id, ai$pair_id))
ai <- ai[match(human$pair_id, ai$pair_id), ]

set.seed(42)
repetitions <- 10000L
pair_indices <- replicate(repetitions, sample.int(nrow(human), replace = TRUE))
effects <- do.call(rbind, lapply(external_tests$feature, function(feature) {
  difference <- ai[[feature]] - human[[feature]]
  stopifnot(all(is.finite(difference)))
  boot <- apply(matrix(difference[pair_indices], nrow = nrow(human)), 2L, median)
  interval <- quantile(boot, c(0.025, 0.975), names = FALSE)
  data.frame(feature = feature, pairs = nrow(human), bootstrap_replicates = repetitions,
             median_paired_ai_minus_human = median(difference),
             percentile_95_lower = interval[1L], percentile_95_upper = interval[2L])
}))
stopifnot(isTRUE(all.equal(effects$median_paired_ai_minus_human,
                           external_tests$paired_ai_minus_human)))
write.csv(effects, output, row.names = FALSE, fileEncoding = "UTF-8")
