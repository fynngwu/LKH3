#include "LKH.h"
#include "lkhinstr.h"
#include "Segment.h"

/**
 * Modified Penlaty function for CVRPTW instances.
 * The basic idea behind this optimization is to exploit the fact
 * that at each call only few "routes" (aka petals) have been
 * modified, and we can retrieve this petals simply by looking
 * at the saved Opt-moves in the SwapStack array.
 * The implementantio becames less general (since not all the
 * checked tour are obtained from Opt moves), so in some
 * special (and few) cases the old penalty is still called.
 * 
 * Differently form the CVRP Penalty, in this case the asymmetric 
 * representation of the solution require some further adaptations.
 * 
 * At the beginning of the function a setup phase is needed to compute
 * the previous partial penalty associated to the involved routes.
 * 
 * In this phase:
 * - The old partial penalty is computed.
 * - The depot-copy at the start of the routes is stored in 
 *   cava_NodeCache.
 * - The minNode of each route is saved to further speeding up the 
 *   route explorarion.
 * 
 * Each route is considered only once using the "flag" field of the 
 * RouteData.
 * **Differently from the CVRP penalty case**, here each depot copy 
 * is considered as part of the route that follows in the tour 
 * representation.
 * Moreover the field RouteData::PetalRank is used to find which is 
 * the first node (minNode) of the route touched by the current r-Opt 
 * move. 
 * It will be used later to skip the initial part of the route. 
 * (NOTE: the same could have been made for the last node, however the 
 * overhead introduced by that change has shown to be greater of the 
 * actual improvement).
 *  
 * After the setup phase, the actual check starts.
 * The depot-copies saved in the cava_NodeCache are used to retrieve 
 * the RouteData information. The minNode tell the starting point, 
 * while the minNode->prevCostSum, minNode->prevDemandSum and  
 * minNode->prevPenalty fileds are used to initialize the relative 
 * variables (CostSum, DemandSum and P), warmstarting the route
 * exploration.
 * 
 * The route iteration proceed only forward in this case, until an 
 * early-exit condition, or a depot-copy is found.
 * 
 * When an improvement is found, the update function is called.
 * The cava_NodeCache is used to rapidly retrieve which routes need to 
 * be updated.
 * In this case a more complex update procedure needs to be 
 * accomplished, since, along with the new partial penalty of the route, 
 * also the Node::prevCostSum, Node::prevDemandSum and 
 * Node::prevPenalty fileds of each node of the route need to be updated.
 */

//#define REDUNDANT_CHECK /* ONLY DEBUG: checks old and new and assert they are the same. */
GainType Penalty_CVRPTW()
{
    long long instr_tok_penalty = INSTR_TICK(INSTR_PENALTY);

    static _Thread_local Node *StartRoute = 0;
    Node *N, *NextN, *CurrentRoute;
    GainType CostSum, DemandSum, P = 0;
    int Forward = SUCC(Depot)->Id != Depot->Id + DimensionSaved;
    int Size;

    if (!StartRoute)
        StartRoute = Depot;
    if (StartRoute->Id > DimensionSaved)
        StartRoute -= DimensionSaved;
    N = StartRoute;
    do
    {
        CurrentRoute = N;
        CostSum = DemandSum = 0;
        Size = -1;
        do
        {
            ++Size;
            if (N->Id <= Dim && N != Depot)
            {
                if ((DemandSum += N->Demand) > Capacity)
                    P += DemandSum - Capacity;
                if (CostSum < N->Earliest)
                    CostSum = N->Earliest;
                if (CostSum > N->Latest)
                    P += CostSum - N->Latest;
                if (P > CurrentPenalty ||
                    (P == CurrentPenalty && CurrentGain <= 0))
                {
                    StartRoute = CurrentRoute;
                    { INSTR_TOCK(INSTR_PENALTY, instr_tok_penalty); return  CurrentPenalty + (CurrentGain > 0); }
                }
                CostSum += N->ServiceTime;
            }
            NextN = Forward ? SUCC(N) : PREDD(N);

            CostSum += (C(N, NextN) - N->Pi - NextN->Pi) / Precision;
            N = Forward ? SUCC(NextN) : PREDD(NextN);
        } while (N->DepotId == 0);
        if (Size < MTSPMinSize)
            P += MTSPMinSize - Size;
        if (CostSum > Depot->Latest &&
            ((P += CostSum - Depot->Latest) > CurrentPenalty ||
             (P == CurrentPenalty && CurrentGain <= 0)))
        {
            StartRoute = CurrentRoute;
            { INSTR_TOCK(INSTR_PENALTY, instr_tok_penalty); return  CurrentPenalty + (CurrentGain > 0); }
        }
    } while (N != StartRoute);
    { INSTR_TOCK(INSTR_PENALTY, instr_tok_penalty); return  P; }
}
