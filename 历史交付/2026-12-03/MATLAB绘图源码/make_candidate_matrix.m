%% Qualitative comparison matrix for five passive compliant mechanisms.

clear; clc; close all;
outDir = fullfile(fileparts(mfilename("fullpath")), "output");
if ~exist(outDir, "dir"), mkdir(outDir); end

names = ["Single spring", "Three-spring RCC", "Ball-joint float", ...
    "Flexure hinge", "Multi-point support", "Hybrid compliant"];
criteria = ["Adaptation", "Stability", "Lightweight", "Manufacturability", "FTO space"];
scores = [45 30 92 96 88; 88 82 78 72 62; 82 61 74 78 70; ...
          80 77 88 55 64; 92 91 62 44 48; 94 92 78 64 56];

fig = figure("Color", "white");
imagesc(scores);
colormap(flipud(gray(256)));
colorbar;
clim([20 100]);
set(gca, "XTick", 1:numel(criteria), "XTickLabel", criteria, ...
    "YTick", 1:numel(names), "YTickLabel", names, "TickLength", [0 0]);
hold on;
for row = 1:size(scores, 1)
    for col = 1:size(scores, 2)
        text(col, row, string(scores(row,col)), "HorizontalAlignment", "center", ...
            "VerticalAlignment", "middle", "FontWeight", "bold");
    end
end
yline(5.5, "Color", [0.835 0.369 0], "LineWidth", 1.5);
title("Qualitative candidate comparison (score / 100)");

export_publication_figure(fig, fullfile(outDir, "candidate_matrix"), 6.5, 3.8);
close(fig);
