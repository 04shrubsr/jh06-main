export interface Reading {
  id: number;
  meter_id: string;
  timestamp: string;   // ISO string when sent as JSON
  value: number;
  max: number | null;
  min: number | null;
  unit: string;
}