#include "LKH.h"
#include "Contract.h"

ContractCounter Contract_Total;
long long Contract_ScanRoutes;
long long Contract_ScanUnits;

void contract_init(void)
{
    Contract_Total.calls = Contract_Total.accepted = Contract_Total.rejected = 0;
    Contract_Total.early_exit = Contract_Total.route_entries = Contract_Total.units_walked = 0;
    Contract_ScanRoutes = Contract_ScanUnits = 0;
}

void contract_finish(void)
{
    const ContractCounter *c = &Contract_Total;
    FILE *f = SINTEFSolutionFileName ? fopen(SINTEFSolutionFileName, "a") : stdout;
    double per_accept = c->accepted ? (double) c->route_entries / c->accepted : 0.0;
    if (!f)
        return;
    fprintf(f,
        "# contract.calls = %lld\n"
        "# contract.accepted = %lld\n"
        "# contract.rejected = %lld\n"
        "# contract.early_exit = %lld\n"
        "# contract.route_entries = %lld\n"
        "# contract.units_walked = %lld\n"
        "# contract.route_entries_per_accept = %.2f\n"
        "# contract.early_exit_share = %.4f\n",
        c->calls, c->accepted, c->rejected, c->early_exit, c->route_entries,
        c->units_walked, per_accept, c->calls ? (double) c->early_exit / c->calls : 0.0);
    if (f != stdout)
        fclose(f);
}
