#include "LKH.h"
#include "Contract.h"
#include "lkhinstr.h"
#include "Segment.h"

/**
 * Modified Penalty function for CVRP instances.
 * The basic idea behind this optimization is to exploit the fact
 * that at each call only few routes (aka petals) have been
 * modified, and we can retrieve this routes simply by looking
 * at the saved Opt moves in the SwapStack array.
 * The implementantio becames less general (since not all the
 * checked tour are obtained from Opt moves), so in some
 * special (and luckily few) cases the old penalty is still called.
 * 
 * At the beginning of the function a setup phase is needed to compute
 * the previous partial penalty associated to the involved routes.
 * 
 * In this phase, each route is considered only once using the "flag" field 
 * of the RouteData.
 * Since depot-copies are part of two differen routes, when counting the 
 * number of routes they are ignored (to avoid ambiguities). 
 * Indeed, depot-copies are not assigned to any real route. They all point 
 * to the same "dummy" RouteData (at index 0 or RouteData array).
 * Empty routes are a special case. In this case, to recognize what
 * originally was an empty route (recall that we only have the
 * proposed solution, the previous one needs to be restored, so
 * we cannot have it), in RouteData is stored the depot pair
 * representing the empty route.
 * 
 * After the setup phase, the actual check starts.
 * As starting point for the penalty computation, only the non-depot nodes 
 * of the current r-Opt move in the SwapStack are considered. Each 
 * non-depot node of the move is marked using the PFlag.
 * In this way, before starting to iterate over a route we can verify if that 
 * routed has been alredy been checked. When a unexplored route is found
 * all the PFlag of its nodes are set to 0 again to avoid multiple checks 
 * for the same route.
 * 
 * The route iteration proceed from the starting node forward until a 
 * depot-copy is found. Then it start again from the starting node 
 * and proceed backward, again untile a depot-copy is found.
 * 
 * When an improvement is found, the update function is called.
 * This function simply iterates over the full tour, updateding each 
 * RouteData value. The index of each route is given by the DepotId of 
 * the depot-copy at the start of that route following the current 
 * tour orientation (which go from 1 to SALESMEN).
 * In this way, every node of the the tour has its own route associated,
 * with its previous penalty.
 */
//#define REDUNDANT_CHECK /* ONLY DEBUG: checks old and new and assert they are the same. */
GainType Penalty_CVRP_Counted()

{
    long long instr_tok_penalty = INSTR_TICK(INSTR_PENALTY);

    static Node *StartRoute = 0;
    Node *N, *CurrentRoute;
    GainType DemandSum, DistanceSum, P = 0;
    int Size;
    if (!StartRoute)
        StartRoute = Depot;
    if (StartRoute->Id > DimensionSaved)
        StartRoute -= DimensionSaved;
    N = StartRoute;
    do
    {
        CurrentRoute = N; ++Contract_ScanRoutes;
        DemandSum = 0;
        Size = -1;
        do
        {
            ++Size; ++Contract_ScanUnits;
            DemandSum += N->Demand;
        } while ((N = SUCC(N))->DepotId == 0);
        if (Size < MTSPMinSize)
            P += MTSPMinSize - Size;
        if (DemandSum > Capacity &&
            ((P += DemandSum - Capacity) > CurrentPenalty ||
             (P == CurrentPenalty && CurrentGain <= 0)))
        {
            StartRoute = CurrentRoute;
            { INSTR_TOCK(INSTR_PENALTY, instr_tok_penalty); return  CurrentPenalty + (CurrentGain > 0); }
        }
        if (DistanceLimit != DBL_MAX)
        {
            DistanceSum = 0;
            N = CurrentRoute;
            do
            {
                DistanceSum += (C(N, SUCC(N)) - N->Pi - SUCC(N)->Pi) /
                               Precision;
                if (!N->DepotId)
                    DistanceSum += N->ServiceTime;
            } while ((N = SUCC(N))->DepotId == 0);
            if (DistanceSum > DistanceLimit &&
                ((P += DistanceSum - DistanceLimit) > CurrentPenalty ||
                 (P == CurrentPenalty && CurrentGain <= 0)))
            {
                StartRoute = CurrentRoute;
                { INSTR_TOCK(INSTR_PENALTY, instr_tok_penalty); return  CurrentPenalty + (CurrentGain > 0); }
            }
        }
    } while (N != StartRoute);
    { INSTR_TOCK(INSTR_PENALTY, instr_tok_penalty); return  P; }
}
/* Contract wrapper: measurement only, see src/lkhinstr/Contract.h */
GainType Penalty_CVRP()
{
    GainType P;
    Contract_ScanRoutes = Contract_ScanUnits = 0;
    P = Penalty_CVRP_Counted();
    Contract_Total.calls++;
    Contract_Total.route_entries += Contract_ScanRoutes;
    Contract_Total.units_walked += Contract_ScanUnits;
    if (P < CurrentPenalty || (P == CurrentPenalty && CurrentGain > 0))
        Contract_Total.accepted++;
    else
        Contract_Total.rejected++;
    return P;
}
