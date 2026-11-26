#!/usr/bin/env Rscript

library(ggplot2)
library(dplyr)
library(tidyr)
library(scales)

# Parse command line arguments
args <- commandArgs(trailingOnly = TRUE)

if (length(args) < 1) {
  stop("Usage: Rscript plot_benchmarks.R <input_csv_file> [output_dir]")
}

input_file <- args[1]
output_dir <- if (length(args) > 1) args[2] else "."

# Check if input file exists
if (!file.exists(input_file)) {
  stop(paste("File not found:", input_file))
}

# Create output directory if it doesn't exist
if (!dir.exists(output_dir)) {
  dir.create(output_dir, recursive = TRUE)
  cat("Created output directory:", output_dir, "\n")
}

# Read the data
df <- read.csv(input_file, stringsAsFactors = FALSE)
cat("Read", nrow(df), "rows from", input_file, "\n")
cat("Columns:", paste(colnames(df), collapse = ", "), "\n")

# Convert failed column to numeric (TRUE -> 1, FALSE -> 0)
df$failed <- as.numeric(as.logical(df$failed))
cat("Failed column values:", paste(unique(df$failed), collapse = ", "), "\n")

# Convert memory from bytes to GB
df$mem_peak_gb <- df$mem_peak_bytes / (1024^3)

# Create a numeric dataset order
dataset_order <- c("100", "500", "1000", "5000", "10000", "25000", "50000")
df$dataset <- factor(df$dataset, levels = dataset_order)

# Remove failed runs
df_clean <- df %>% filter(failed == 0)
cat("After filtering failed runs:", nrow(df_clean), "rows\n")
cat("Unique stages:", paste(unique(df_clean$stage), collapse = ", "), "\n")

# Create tool+threads identifier for grouping
df_clean <- df_clean %>%
  mutate(tool_threads = paste0(tool, " (", threads, "T)"))

# Prepare data for plotting
df_plot <- df_clean %>%
  select(tool, stage, dataset, threads, mean_s, mem_peak_gb, tool_threads) %>%
  pivot_longer(
    cols = c(mean_s, mem_peak_gb),
    names_to = "measurement",
    values_to = "value"
  ) %>%
  mutate(
    measurement = factor(
      measurement,
      levels = c("mean_s", "mem_peak_gb"),
      labels = c("Wall Clock Time (seconds)", "Peak Memory (GB)")
    )
  )

# Get unique stages
stages <- unique(df_clean$stage)
cat("Processing", length(stages), "stage(s):", paste(stages, collapse = ", "), "\n")

# Create plot for each stage
for (s in stages) {
  tryCatch(
    {
      cat("Processing stage:", s, "\n")
      df_stage <- df_plot %>% filter(stage == s)
      cat("  - Data points for this stage:", nrow(df_stage), "\n")

      p <- ggplot(df_stage, aes(x = dataset, y = value, color = tool, shape = factor(threads), group = tool_threads)) +
        geom_point(size = 3, alpha = 0.7) +
        geom_line(alpha = 0.5) +
        facet_wrap(~measurement, scales = "free_y") +
        scale_y_log10(labels = label_number()) +
        scale_shape_manual(
          name = "Threads",
          values = c("1" = 16, "2" = 17, "4" = 18, "8" = 15, "16" = 8)
        ) +
        scale_color_brewer(palette = "Set1", name = "Tool") +
        labs(
          title = paste("Benchmark Results -", s, "Stage"),
          x = "Dataset Size (samples)",
          y = "Measured Value"
        ) +
        theme_minimal() +
        theme(
          axis.text.x = element_text(angle = 45, hjust = 1),
          legend.position = "bottom",
          plot.title = element_text(face = "bold")
        )

      # Create output filename
      output_file <- file.path(output_dir, paste0("benchmark_", gsub(" ", "_", tolower(s)), ".jpeg"))

      # Save plot
      ggsave(output_file, plot = p, width = 12, height = 7, dpi = 300)

      cat("Saved:", output_file, "\n")
    },
    error = function(e) {
      cat("ERROR in stage", s, ":", e$message, "\n")
    }
  )
}

cat("Plotting complete!\n")
