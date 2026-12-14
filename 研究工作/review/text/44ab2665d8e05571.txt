function export_publication_figure(fig, stem, widthInches, heightInches)
%EXPORT_PUBLICATION_FIGURE Export a light, vector-first publication figure.
% Style rules are informed by hanlulong/matlab-plot-skill (MIT).

arguments
    fig matlab.ui.Figure
    stem {mustBeTextScalar}
    widthInches (1,1) double {mustBePositive} = 6.5
    heightInches (1,1) double {mustBePositive} = 4.0
end

set(fig, "Color", "white", "Units", "inches", ...
    "Position", [1 1 widthInches heightInches]);
set(findall(fig, "-property", "FontName"), "FontName", "Microsoft YaHei");
set(findall(fig, "Type", "axes"), ...
    "Box", "off", "TickDir", "out", "LineWidth", 0.8, ...
    "FontSize", 9);
set(findall(fig, "-property", "LineWidth"), "LineWidth", 1.2);

axisList = findall(fig, "Type", "axes");
for k = 1:numel(axisList)
    axisList(k).Color = "white";
    grid(axisList(k), "on");
    axisList(k).GridAlpha = 0.16;
end

exportgraphics(fig, stem + ".pdf", "ContentType", "vector", ...
    "BackgroundColor", "white");
exportgraphics(fig, stem + ".png", "Resolution", 300, ...
    "BackgroundColor", "white");
end
