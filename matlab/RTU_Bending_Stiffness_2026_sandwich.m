clear variables; 
close all; 
clc

folder='E:\Sandwich\Sandwich 25.02.2026\CSV';
cd(folder);

row_skip=53;% number of rows to skip in the data file

l1=60; % distance between bottom support and top loading point
l2=60; % distance between top loading points
l=2*l1+l2; % distance between bottom supports
h=13; %specimen thickness

xv=0:6:60;
%% READING IN DATA FROM METRUM %%

data_matrix=readtable('2.2-E7.5-1.CSV','NumHeaderLines',row_skip);
data_matrix(:,3:13);
data_matrix=rmmissing(data_matrix);
data_matrix=table2array(data_matrix);

[nr,nc]=size(data_matrix); %nr = NUMBER OF ROWS AND COLUMNS

Mx=zeros(nr,1); %array for bending moment values
kx=zeros(nr,1); %array for midplane curvature values

for k=1:nr
     Mx(k,1)=((data_matrix(k,1))/2)*(l1); %bending moment in [N*mm]
     pf=polyfit(xv(1,:),data_matrix(k,3:13),2); % fitting deformed shape of the beam with 2nd order polynomial
     kx(k,1)=2*pf(1); %curvature of the beam in [1/mm]
end

plot(kx,-Mx,'o','MarkerSize',3);
kxMx=cat(2,kx,-Mx);
epsx=kx*(h/2);