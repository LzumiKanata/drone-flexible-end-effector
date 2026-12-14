%% Probability-impact risk map used in the proposal.

clear; clc; close all;
outDir = fullfile(fileparts(mfilename("fullpath")), "output");
if ~exist(outDir, "dir"), mkdir(outDir); end

labels = ["R1 sensor/testbed", "R2 lateral compliance", "R3 patent overlap", ...
    "R4 uncertain simulation", "R5 fabrication error", "R6 unknown probe"];
probability = [0.68 0.58 0.52 0.72 0.46 0.64];
impact = [0.82 0.76 0.90 0.56 0.65 0.48];

fig = figure("Color", "white");
hold on;
imagesc([0 1], [0 1], eye(3));
colormap([0.85 0.93 0.97; 0.98 0.94 0.78; 0.96 0.82 0.77]);
scatter(probability, impact, 65, "filled", "MarkerFaceColor", [0.1 0.1 0.1]);
for i = 1:numel(labels)
    text(probability(i)+0.015, impact(i)+0.015, sprintf("R%d", i), ...
        "FontSize", 8, "FontWeight", "bold");
end
xlim([0 1]); ylim([0 1]);
xticks([1/6 1/2 5/6]); xticklabels(["Low" "Medium" "High"]);
yticks([1/6 1/2 5/6]); yticklabels(["Low" "Medium" "High"]);
xlabel("Probability"); ylabel("Impact");
axis square;
title("Project risk matrix");

export_publication_figure(fig, fullfile(outDir, "risk_matrix"), 5.4, 4.2);
close(fig);
