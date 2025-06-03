import os
import pandas as pd
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu, skew, kurtosis
from statsmodels.stats.multitest import multipletests
from rpy2.robjects import pandas2ri, Formula, r
import matplotlib.pyplot as plt
import seaborn as sns
from rpy2.robjects.packages import importr
from rpy2.robjects.conversion import localconverter
import argparse
import traceback


# Import R packages
lme4 = importr('lme4')
lmerTest = importr('lmerTest')
mgcv = importr('mgcv')
base = importr('base')
stats = importr('stats')
DHARMa = importr('DHARMa')

CONFIG_LEVELS = ['si', 'se']
PLANNER_LEVELS = [
    "RRTConnect", "RRT", "RRTstar", "TRRT", "BiTRRT", "LBTRRT", "PDST", "EST", "ProjEST", "BiEST",
    "STRIDE", "FMT", "BFMT", "PRM", "LazyPRM", "PRMstar", "LazyPRMstar", "SBL", "SPARS",
    "SPARStwo", "KPIECE", "BKPIECE", "LBKPIECE"
]

# Perform Fisher's exact test for binary data (e.g., 'solved').
def fisher_test(group1, group2):
    table = [[np.sum(group1==1), np.sum(group1==0)],
             [np.sum(group2==1), np.sum(group2==0)]]
    _, p = fisher_exact(table)
    return p

# Perform Mann-Whitney U test for continuous data.
def mann_whitney(group1, group2):
    if len(group1) == 0 or len(group2) == 0:
        return np.nan
    try:
        _, p = mannwhitneyu(group1, group2)
        return p
    except:
        return np.nan

# Perform non-parametric tests comparing 'si' and 'se' configurations across all metrics.
def perform_significance_tests(data, metric):
    sig_test = []
    # Group data by scene, motion, planner for paired comparisons
    for (scene, motion, planner), group in data.groupby(['scene', 'motion', 'planner']):
        si_vals = group[group['config']=='si'][metric].dropna().values
        se_vals = group[group['config']=='se'][metric].dropna().values
        if len(si_vals) == 0 or len(se_vals) == 0:
            pval = np.nan
            diff = np.nan
        else:
            if metric == 'solved':
                pval = fisher_test(si_vals, se_vals)
                diff = np.mean(se_vals) - np.mean(si_vals)
            else:
                pval = mann_whitney(si_vals, se_vals)
                diff = np.median(se_vals) - np.median(si_vals)
        sig_test.append({
            'scene': scene,
            'motion': motion,
            'planner': planner,
            'metric': metric,
            'p_value': pval,
            'diff': diff
        })
    sig_test_df = pd.DataFrame(sig_test)

    # FDR correction for multiple testing within each metric
    pvals = sig_test_df['p_value'].values
    valid = ~np.isnan(pvals)
    if valid.sum() > 0:
        _, adj_p, _, _ = multipletests(pvals[valid], method='fdr_bh')
        sig = adj_p < 0.05
        sig_test_df['p_value_adj'] = np.nan
        sig_test_df['significance_adj'] = False
        idx = sig_test_df.index[valid]
        sig_test_df.loc[idx, 'p_value_adj'] = adj_p
        sig_test_df.loc[idx, 'significance_adj'] = sig
    else:
        sig_test_df['p_value_adj'] = np.nan
        sig_test_df['significance_adj'] = False
    return sig_test_df

def plot_distribution(data, metric, distribution_plot_dir):
    os.makedirs(distribution_plot_dir, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.histplot(data[metric], kde=True, ax=axes[0])
    axes[0].set_title(f"{metric} - Original")

    log_col = f"log10_{metric}"
    data[log_col] = np.log10(data[metric].replace(0, np.nan)).replace(-np.inf, np.nan).dropna()
    sns.histplot(data[log_col], kde=True, ax=axes[1])
    axes[1].set_title(f"{metric} - Log10 Transformed")

    plt.tight_layout()
    filename = os.path.join(distribution_plot_dir, f"{metric}_distribution.png")
    plt.savefig(filename)
    plt.close()
    print(f"📈 Distribution plot saved to: {filename}")

    return {
        "skew": skew(data[metric].dropna()),
        "kurtosis": kurtosis(data[metric].dropna()),
        "log10_skew": skew(data[log_col].dropna()),
        "log10_kurtosis": kurtosis(data[log_col].dropna())
    }

# 
def collect_scores_per_metric(data, metric):
    if metric == 'solved':
        scores = data.groupby('planner')['solved'].mean().to_dict()
    else:
        values = data[['planner', metric]].copy()
        min_val = values[metric].min()
        max_val = values[metric].max()
        if min_val == max_val:
            values['score'] = 1.0
        else:
            # Reverse normalization
            values['score'] = 1.0 - (values[metric] - min_val) / (max_val - min_val)

        scores = values.groupby('planner')['score'].median().to_dict()
    return scores

# Convert Pandas DataFrame to R DataFrame and set factor levels
def prepare_r_dataframe(data, metric):
    with localconverter(pandas2ri.converter):
        r_df = pandas2ri.py2rpy(data)
    r.assign("r_df", r_df)
    r(f'''
        r_df$config <- factor(r_df$config, levels=c({", ".join(f'"{x}"' for x in CONFIG_LEVELS)}))
        r_df$planner <- factor(r_df$planner, levels=c({", ".join(f'"{x}"' for x in PLANNER_LEVELS)}))
        r_df$scene <- as.factor(as.character(r_df$scene))
        r_df$motion <- as.factor(as.character(r_df$motion))
    ''')
    return r["r_df"]

def fit_model(data, metric, method, is_binary, diag_stats={}, residual_plot_dir=".", label_suffix=""):
    # Set formula according to model type
    if method in ['glmm', 'lmm']:
        formula_str = f"{metric} ~ config * planner + (1|scene) + (1|motion)"
    else:
        formula_str = f"{metric} ~ config * planner + s(scene, bs='re') + s(motion, bs='re')"
    
    r_df = prepare_r_dataframe(data, metric)
    r.assign("formula_str", formula_str)
    
    # Fit model using different R functions according to data type and method
    try:
        if is_binary:
            if method == 'glmm':
                model = lme4.glmer(Formula(formula_str), data=r_df, family=stats.binomial())
            elif method == 'gam':
                r(f'model <- gam(as.formula(formula_str), data=r_df, family=binomial())')
                model = r["model"]
            else:
                raise ValueError("Unsupported model type for binary response")
        else:
            if method == 'lmm':
                model = lmerTest.lmer(Formula(formula_str), data=r_df)
            elif method == 'glmm':
                model = lme4.glmer(Formula(formula_str), data=r_df, family=stats.Gamma(link="log"))
            elif method == 'gam':
                if not label_suffix:
                    r(f'model <- gam(as.formula(formula_str), data=r_df, family=Gamma(link="log"))')
                else:
                    r(f'model <- gam(as.formula(formula_str), data=r_df)')
                model = r["model"]
            else:
                raise ValueError("Unknown method")

        # Get model summary
        summary = base.summary(model)

        # Perform model diagnostics using DHARMa
        r.assign("model", model)
        r("sim_res <- DHARMa::simulateResiduals(fittedModel = model, plot = FALSE)")
        dispersion = r("DHARMa::testDispersion(sim_res)")
        uniformity = r("DHARMa::testUniformity(sim_res)")
        outliers = r("DHARMa::testOutliers(sim_res)")

        # Store diagnostic statistics
        diag_key = f"{method}_{label_suffix}_{metric}" if label_suffix else f"{method}_{metric}"
        diag_stats[diag_key] = {
            'dispersion_p': dispersion.rx2('p.value')[0],
            'uniformity_p': uniformity.rx2('p.value')[0],
            'outlier_p': outliers.rx2('p.value')[0],
            'AIC': stats.AIC(model)[0],
            'BIC': stats.BIC(model)[0]
        }

        # Generate residual plot
        os.makedirs(residual_plot_dir, exist_ok=True)
        filename = os.path.join(residual_plot_dir, f"{diag_key}_residuals.png")
        r(f'''
            png(filename="{filename}", width=800, height=600)
            plot(sim_res)
            dev.off()
        ''')
        print(f"📊 Residual plot saved to: {filename}")

        # store fixed effects coefficient table
        if method != 'gam':
            coef_matrix = summary.rx2('coefficients')
        else:
            coef_matrix = summary.rx2('p.table')
        fixef_df = pd.DataFrame(np.array(coef_matrix), columns=coef_matrix.colnames)
        fixef_df.insert(0, 'term', coef_matrix.rownames)
        pval_col = next((col for col in fixef_df.columns if 'Pr' in col or 'p' in col), None)
        if pval_col:
            fixef_df['significance'] = fixef_df[pval_col].apply(
                lambda p: '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else '.' if p < 0.1 else '')

        return fixef_df

    except Exception as e:
        print(f"❌ Error fitting {method} model for {metric}: {e}")
        traceback.print_exc()
        return pd.DataFrame({'Error': [str(e)]})

def get_model_subset(df, metric):
    if metric == 'solved':
        subset = df[df['scene'].isin(['sr', 'dr'])]
    elif metric == 'time':
        subset = df[df['solved'] == 1]
    else:
        subset = df[(df['scene'].isin(['sr', 'dr'])) & (df['solved'] == 1)]
    cols = ['scene', 'motion', 'planner', 'config', metric]
    return subset[cols].dropna().copy()

def analyze_datasets(input_file, output_excel, residual_plot_dir, distribution_plot_dir):
    # 1. Import datasets and initial process
    si_df = pd.read_excel(input_file, sheet_name='si_analysis_data')
    se_df = pd.read_excel(input_file, sheet_name='se_analysis_data')

    si_df['config'], se_df['config'] = 'si', 'se'
    df = pd.concat([si_df, se_df], ignore_index=True)

    metrics = ['solved', 'time', 'path_length', 'path_smoothness', 'avg_condition_number']
    results, diag_stats, dist_stats, planner_scores, sig_tests_raw, sig_tests_log= {}, {}, {}, {}, [], []

    # 2. fit differrent models
    for metric in metrics:
        data = get_model_subset(df, metric)
        is_binary = (metric == 'solved')
        
        # Perform non-parametric significance tests for raw data
        sig_test_df = perform_significance_tests(data, metric)
        sig_tests_raw.append(sig_test_df) 

        # Draw an overall distribution map of metric
        if not is_binary:
            print(f"🟡 Performing distribution analysis for {metric}...")
            dist_stats[metric] = plot_distribution(data, metric, distribution_plot_dir)
        
        # Calculate the scores of the metric for every planner.
        print(f"🟡 Computing {metric} score for every planner...")
        score_dict = collect_scores_per_metric(data, metric)
        planner_scores[metric] = score_dict

        print(f"🟡 Analyzing metric: {metric}...")   
        if metric == 'time':
            for method in ['lmm', 'glmm', 'gam']:
                res = fit_model(data, metric, method, is_binary, diag_stats, residual_plot_dir)
                results[f"{method}_{metric}"] = res
        else:
            for method in ['glmm', 'gam']:
                res = fit_model(data, metric, method, is_binary, diag_stats, residual_plot_dir)
                results[f"{method}_{metric}"] = res
        if not is_binary:
            log_metric = f"log10_{metric}"
            data[log_metric] = np.log10(data[metric].replace(0, np.nan)).replace(-np.inf, np.nan)
            data_log = data.drop(columns=[metric]).rename(columns={log_metric: metric}).dropna()
            # Perform non-parametric significance tests for log data
            sig_test_df = perform_significance_tests(data_log, metric)
            sig_tests_log.append(sig_test_df)
            for method in ['lmm', 'gam']:
                res_log = fit_model(data_log, metric, method, is_binary, 
                                    diag_stats, residual_plot_dir, label_suffix="log10")
                results[f"{method}_log10_{metric}"] = res_log
    # Summarize all significance test results
    sig_tests_raw_all = pd.concat(sig_tests_raw, ignore_index=True)
    sig_tests_log_all = pd.concat(sig_tests_log, ignore_index=True)
    # Calculate the total score of each metric of the planner
    metric_map = {
        'solved': 'Erfolgsrate',
        'time': 'Planungszeit',
        'path_length': 'Pfadlänge',
        'path_smoothness': 'Pfadglätte',
        'avg_condition_number': 'Manipulierbarkeit'
    }
    score_df = pd.DataFrame(planner_scores).T.rename(index=metric_map).fillna(0.0)
    score_df.loc['Gesamtpunktzahl'] = score_df.sum(numeric_only=True)
    score_df = score_df.loc[:, score_df.loc['Gesamtpunktzahl'].sort_values(ascending=False).index]

    # 4. Write the results in Excel
    print(f"😉 starting to save results...")
    with pd.ExcelWriter(output_excel) as writer:
        pd.DataFrame.from_dict(dist_stats, orient='index').rename_axis("metric").reset_index()\
          .to_excel(writer, sheet_name='distribution_stats', index=False)
        pd.DataFrame.from_dict(diag_stats, orient='index').rename_axis("model_metric").reset_index()\
          .to_excel(writer, sheet_name='diagnostics', index=False)
        score_df.to_excel(writer, sheet_name='score_table', index=True)
        sig_tests_raw_all.to_excel(writer, sheet_name='significance_raw_test', index=False)
        sig_tests_log_all.to_excel(writer, sheet_name='significance_log_test', index=False)
        for name, res in results.items():
            res.to_excel(writer, sheet_name=name[:31], index=False)
    print(f"✅ All results saved to: {output_excel}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mixed Effects Model Analysis for Motion Planning")
    parser.add_argument('input_file', help="Excel file with si and se sheets")
    parser.add_argument('--output_excel', default="analysis_results.xlsx", help="Output Excel file")
    parser.add_argument('--residual_plot_dir', default="residual_plots", help="Directory to save residual plots")
    parser.add_argument('--distribution_plot_dir', default="distribution_plots", help="Directory to save distribution plots")
    args = parser.parse_args()

    analyze_datasets(args.input_file, args.output_excel, args.residual_plot_dir, args.distribution_plot_dir)