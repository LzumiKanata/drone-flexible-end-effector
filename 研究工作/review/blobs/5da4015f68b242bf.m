%% Equivalent stiffness trade-off for three tilted elastic supports.

clear; clc; close all;
outDir = fullfile(fileparts(mfilename("fullpath")), "output");
if ~exist(outDir, "dir"), mkdir(outDir); end

alpha = linspace(10, 80, 400);
kSpring = 1500;
kNormal = 3*kSpring*cosd(alpha).^2;
kTangential = 1.5*kSpring*sind(alpha).^2;

fig = figure("Color", "white");
tiledlayout(fig, 1, 2, "TileSpacing", "compact", "Padding", "compact");

nexttile;
plot(alpha, kNormal, "LineWidth", 1.6, "Color", [0 0.447 0.741]); hold on;
plot(alpha, kTangential, "--", "LineWidth", 1.6, "Color", [0.835 0.369 0]);
xlim([10 80]); ylim([0 5000]);
xlabel("Support angle alpha / deg");
ylabel("Equivalent stiffness / (N/m)");
legend("k_n", "k_t", "Box", "off");
grid on;
text(10, 4550, "k_t / k_n = 0.5 tan^2(alpha)", "FontSize", 9);

nexttile;
[kGrid, ratioGrid] = meshgrid(linspace(300, 3200, 220), linspace(0, 2, 220));
benefit = 1 ./ (1 + kGrid/1200);
lateral = 1 ./ (1 + exp(-8*(ratioGrid - 0.72)));
score = 0.58*benefit + 0.42*lateral;
contourf(kGrid, ratioGrid, score, 18, "LineStyle", "none");
hold on;
contour(kGrid, ratioGrid, score, [0.62 0.62], "LineWidth", 1.5, ...
    "LineColor", [0.835 0.369 0]);
scatter(1450, 1.32, 50, "filled", "MarkerFaceColor", [0.835 0.369 0]);
xlabel("Normal stiffness k_n / (N/m)");
ylabel("Lateral/normal ratio k_t/k_n");
cb = colorbar;
cb.Label.String = "Normalized selection index";

export_publication_figure(fig, fullfile(outDir, "stiffness_map"), 6.5, 3.8);
close(fig);
