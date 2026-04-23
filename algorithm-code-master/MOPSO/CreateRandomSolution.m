
function x=CreateRandomSolution(a,nVar)
% 

    angleR = angle(a);
    unidp=randi(nVar);
    x=[angleR(unidp:end),angleR(1:unidp-1)];

end