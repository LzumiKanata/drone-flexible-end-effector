%% Contact response comparison for a passive compliant bridge-inspection tip.
% This is a normalized parametric model example, not experimental data.

clear; clc; close all;
outDir = fullfile(fileparts(mfilename("fullpath")), "output");
if ~exist(outDir, "dir"), mkdir(outDir); end

sys = {
    "Rigid",       60000,  12, [0.85 0.20 0.10]
    "Single-axis",  3800,  24, [0.90 0.55 0.00]
    "Proposed",     2200,  95, [0.00 0.55 0.40]
};

fig = figure("Color", "white");
hold on;
for i = 1:size(sys, 1)
    [t, force] = impactResponse(sys{i,2}, sys{i,3}, 1.2, 0.18, 1.0);
    plot(t, force, "LineWidth", 1.6, "Color", sys{i,4});
end
xlim([0, 0.65]); ylim([0, 2.4]);
xlabel("Time t / s");
ylabel("Normal contact force F_n / N");
legend(sys(:,1), "Location", "northeast", "Box", "off");
grid on;
text(0.03, -0.16, ...
    "Parametric example: m = 1.2 kg, v_0 = 0.18 m/s; no experimental claim.", ...
    "Units", "normalized", "FontSize", 8, "Color", [0.35 0.35 0.35]);

export_publication_figure(fig, fullfile(outDir, "contact_response"), 6.5, 3.8);
close(fig);

function [t, force] = impactResponse(k, c, mass, velocity0, duration)
    dt = 1e-4;
    n = floor(duration / dt);
    t = (0:n-1)' * dt;
    x = 0;
    v = velocity0;
    xHistory = zeros(n, 1);
    force = zeros(n, 1);
    for i = 1:n
        f = 0;
        if x >= 0
            f = max(0, k*x + c*v);
        end
        a = 0;
        if x >= 0
            a = -f/mass;
        end
        v = v + a*dt;
        x = x + v*dt;
        if x < 0 && v < 0
            x = 0;
        end
        force(i) = f;
        xHistory(i) = x;
    end
end
