% TODO Task 6: implement production-job assignment.

% Derive available machines.
available(M) :- machine_state(M,idle).
% Derive ready production jobs.
ready_job(J) :- job_state(J,waiting), next_operation(J,O).
% Derive suitable job-machine pairs using capable/2.
suitable(J,M) :-
    ready_job(J),
    available(M),
    next_operation(J,O),
    capable(M,O).
% Add a choice rule for alternative assignments.
{ assign(J,M) } :- suitable(J,M).
% Add integrity constraints:
% - one machine per job;
:- assign(J,M1), assign(J,M2), M1 != M2.
% - one job per machine;
:- assign(J1,M), assign(J2,M), J1 != J2.
% - only suitable and available machines may be selected.
:- assign(J,M), not suitable(J,M).
:- assign(J,M), not available(M).
% Ensure progress when valid assignments are possible.
assigned_job(J) :- assign(J,M).
assigned_machine(M) :- assign(J,M).
:- suitable(J,M), not assigned_job(J), not assigned_machine(M).
% Optional: optimize the number or quality of assignments.


#show available/1.
#show ready_job/1.
#show suitable/2.
#show assign/2.
