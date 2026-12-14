%% Twelve-month project schedule.

clear; clc; close all;
outDir = fullfile(fileparts(mfilename("fullpath")), "output");
if ~exist(outDir, "dir"), mkdir(outDir); end

tasks = ["Task and patent review", "Concept freeze", "Modeling and simulation", ...
    "Prototype fabrication", "Bench experiments", "UAV integration", "Reporting"];
startMonth = [1 2 3 5 6 8 9];
endMonth = [3 4 6 7 9 10 12];
colors = lines(numel(tasks));

fig = figure("Color", "white");
hold on;
for i = 1:numel(tasks)
    barh(i, endMonth(i)-startMonth(i)+1, ...
        "BaseValue", startMonth(i)-0.5, "FaceColor", colors(i,:), ...
        "EdgeColor", "none", "BarWidth", 0.55);
end
yticks(1:numel(tasks));
yticklabels(tasks);
set(gca, "YDir", "reverse");
xlim([0.5 12.5]);
xticks(1:12);
xticklabels("M" + string(1:12));
xlabel("Project month");
milestones = [4.5 7.5 10.5 12.5];
mLabels = ["Concept freeze", "Prototype", "Experiment", "Closeout"];
plot(milestones, repmat(numel(tasks)+0.2, size(milestones)), "d", ...
    "MarkerSize", 5, "MarkerFaceColor", [0.835 0.369 0]);
text(milestones, repmat(numel(tasks)+0.45, size(milestones)), mLabels, ...
    "Rotation", 20, "FontSize", 8);
title("Twelve-month implementation schedule");
grid on;

export_publication_figure(fig, fullfile(outDir, "gantt"), 6.5, 3.8);
close(fig);
