export type CrossValue=string|number|boolean|null;
export type CrossRow=Record<string,CrossValue>;
export const DATASETS=['quarterly','annual','monthly','abcCorrelations','monthlyCorrelations','periods','tests','lags','sensitivity','countrySet','countryMap','bSummary','bCorrelations','bQuarterly','segmentQuarterly','peerMedians','peerPanel','peerCosts','hypotheses','evidence'] as const;
export type CrossDataset=typeof DATASETS[number];
export interface CrossSource{dataset:CrossDataset;datasetId:string;relativePath:string;sha256:string;rows:number;columns:number;projectedColumns:number;status:string}
export interface CrossField{field:string;sourceUnit:string;displayUnit:string;definition:string;formula:string;missing:string}
export interface CrossData{schemaVersion:'c-cross-review/1.0';approval:'TEAM_REVIEW_ONLY';researchStatus:'CONDITIONAL_REVIEW';datasets:Record<CrossDataset,CrossRow[]>;fields:Record<CrossDataset,CrossField[]>;sources:CrossSource[];limitations:string[]}
export interface CrossAnalysisProvider{load(signal?:AbortSignal):Promise<CrossData>}
