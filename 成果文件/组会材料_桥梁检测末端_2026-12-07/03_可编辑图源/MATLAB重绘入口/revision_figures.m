function revision_figures(outputDir)
% MATLAB重绘入口：原始数值结果，无噪声、无实测声称。
% 此文件未在本机MATLAB运行；当前交付图由Veusz/draw.io/CAD工具输出。
if nargin < 1, outputDir = fullfile(fileparts(mfilename('fullpath')), 'matlab_export'); end
if ~exist(outputDir,'dir'), mkdir(outputDir); end
rootDir = fileparts(mfilename('fullpath'));
T = readtable(fullfile(rootDir,'boundary_traceable.csv'));
fig = figure('Units','centimeters','Position',[2 2 19 11],'Color','w');
layout = tiledlayout(fig,1,2,'TileSpacing','compact','Padding','compact');
colors = [0 .447 .698; .835 .369 0; 0 .62 .451];
markers = {'o','s','d'}; names = {'P0','Q','QF'}; offset = [-.18 0 .18];
for panel = 1:2
 ax = nexttile(layout); hold(ax,'on');
 for j=1:3
  if panel==1, x=T.([names{j} '_margin_N']); else, x=T.([names{j} '_probe_N']); end
  scatter(ax,x,T.case+offset(j),30,colors(j,:),markers{j},'LineWidth',1.0,'MarkerFaceColor','w');
 end
 if panel==1
  xline(ax,0,'--','Color',[.35 .4 .45]); xlim(ax,[-.4 1.3]); xlabel(ax,'Conservative friction margin (N)');
  legend(ax,names,'Location','northwest','Box','off');
 else
  xline(ax,.8,'--'); xline(ax,1.2,'--'); xlim(ax,[.75 1.3]); xlabel(ax,'Steady probe force (N)');
 end
 ylim(ax,[.4 8.6]); yticks(ax,1:8); ylabel(ax,'Prespecified case');
 set(ax,'FontName','Arial','FontSize',10,'LineWidth',.8,'TickDir','out','Box','off');
end
exportgraphics(fig,fullfile(outputDir,'boundary.pdf'),'ContentType','vector');
C = readtable(fullfile(rootDir,'cam_working_profile.csv'));
keep = C.retraction_mm >= -1e-9 & C.retraction_mm <= 4+1e-9; C=C(keep,:);
assert(max(abs(C.force_N-(.956+.02*C.retraction_mm)))<1e-9);
fig2=figure('Units','centimeters','Position',[2 2 19 11],'Color','w');
layout=tiledlayout(fig2,1,2,'TileSpacing','compact','Padding','compact');
ax=nexttile(layout); hold(ax,'on');
plot(ax,C.pitch_u_mm,C.pitch_v_mm,'--','Color',[.45 .5 .55],'LineWidth',1.2);
plot(ax,C.profile_u_mm,C.profile_v_mm,'Color',colors(1,:),'LineWidth',1.4);
theta=linspace(0,2*pi,200);
for r=[0 2 4]
 [~,i]=min(abs(C.retraction_mm-r));
 plot(ax,C.pitch_u_mm(i)+2.5*cos(theta),C.pitch_v_mm(i)+2.5*sin(theta),'Color',colors(2,:),'LineWidth',1.1);
end
axis(ax,'equal'); xlim(ax,[-5 19]); ylim(ax,[-5 19]); xlabel(ax,'Cam-fixed u (mm)'); ylabel(ax,'Cam-fixed v (mm)');
ax2=nexttile(layout); plot(ax2,C.retraction_mm,C.pressure_deg,'Color',colors(1,:),'LineWidth',1.4);
xlabel(ax2,'Probe retraction (mm)'); ylabel(ax2,'Pressure angle (deg)'); xlim(ax2,[-.1 4.1]); ylim(ax2,[0 30]);
for a=[ax ax2], set(a,'FontName','Arial','FontSize',10,'LineWidth',.8,'TickDir','out','Box','off'); end
exportgraphics(fig2,fullfile(outputDir,'cam.pdf'),'ContentType','vector');
end
