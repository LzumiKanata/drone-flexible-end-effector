%% Run all MATLAB figure generators from this directory.
here = fileparts(mfilename("fullpath"));
addpath(here);
run(fullfile(here, "make_contact_response.m"));
run(fullfile(here, "make_stiffness_map.m"));
run(fullfile(here, "make_candidate_matrix.m"));
run(fullfile(here, "make_gantt.m"));
run(fullfile(here, "make_risk_matrix.m"));
run(fullfile(here, "make_mechanism_schematic.m"));
disp("Figures exported to the output folder.");
