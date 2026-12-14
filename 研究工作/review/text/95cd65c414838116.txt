%% Two-dimensional technical schematic of the proposed compliant end effector.

clear; clc; close all;
outDir = fullfile(fileparts(mfilename("fullpath")), "output");
if ~exist(outDir, "dir"), mkdir(outDir); end

fig = figure("Color", "white");
ax = axes(fig);
hold(ax, "on");
axis(ax, "equal");
axis(ax, "off");
xlim(ax, [-1.5 1.5]); ylim(ax, [-1.1 1.5]);

% Wall and normal
patch([1.18 1.30 1.30 1.18], [-1.0 1.35 1.35 -1.0], ...
    [0.85 0.85 0.85], "EdgeColor", "k", "LineWidth", 1);
quiver(1.25, 0.1, -0.45, 0, 0, "k", "LineWidth", 1.2, "MaxHeadSize", 0.3);
text(0.56, 0.23, "F_n", "FontSize", 10);

% Base and floating plate
line([-0.65 0.65], [0.88 0.88], "Color", "k", "LineWidth", 2);
line([-0.55 0.55], [0.05 0.05], "Color", "k", "LineWidth", 2);

% Three inclined spring supports
for x0 = [-0.45 0 0.45]
    x1 = 0.72*x0;
    drawSpring(ax, x0, 0.86, x1, 0.08, 9, [0 0.45 0.75]);
end

% Central guide, self-alignment center and probe
line([0 0], [0.86 0.22], "Color", [0.2 0.2 0.2], "LineWidth", 2);
plot(0, 0.14, "o", "MarkerSize", 9, "MarkerFaceColor", "k", "MarkerEdgeColor", "k");
line([0 0], [0.04 -0.30], "Color", [0.25 0.25 0.25], "LineWidth", 2);
patch([-0.12 0.12 0.10 -0.10], [-0.30 -0.30 -0.48 -0.48], ...
    [0.84 0.37 0], "EdgeColor", "k", "LineWidth", 1);

text(-0.88, 0.95, "UAV interface", "FontSize", 9);
text(-0.88, 0.0, "Floating platform", "FontSize", 9);
text(-1.08, -0.38, "Replaceable probe", "FontSize", 9);
text(0.25, -0.30, "self-alignment center", "FontSize", 8);

export_publication_figure(fig, fullfile(outDir, "mechanism_schematic"), 6.5, 4.2);
close(fig);

function drawSpring(ax, x1, y1, x2, y2, coils, color)
    t = linspace(0, 1, coils*20);
    ux = x2-x1; uy = y2-y1;
    L = hypot(ux, uy);
    nx = -uy/L; ny = ux/L;
    amp = 0.035;
    x = x1 + ux*t + amp*nx*sin(2*pi*coils*t);
    y = y1 + uy*t + amp*ny*sin(2*pi*coils*t);
    line(ax, x, y, "Color", color, "LineWidth", 1.4);
end
