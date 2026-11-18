/* =========================================================
   api.js — pintu tunggal lapisan layanan untuk komponen
   ---------------------------------------------------------
   Implementasi dipilih saat build lewat VITE_DATA_BACKEND:
     local    → api-local.js    (localStorage, bawaan)
     supabase → api-supabase.js (PostgreSQL + Auth + RLS)

   Komponen tetap mengimpor dari './lib/api'; tidak ada yang perlu diubah
   saat backend diganti (SRS Bab 6.3 dan 8.7).
   ========================================================= */

import { buildReport } from './api-local.js';
import { DATA_BACKEND } from './supabaseClient.js';

export const ACTIVE_DATA_BACKEND = DATA_BACKEND;

/* Implementasi backend dimuat saat fungsi pertama dipanggil. Dengan cara ini
   build VITE_DATA_BACKEND=local tidak ikut membawa supabase-js (bundle utama
   tetap seperti sebelum backend ditambahkan). */
let implPromise = null;
const load = () => {
  if (!implPromise) {
    implPromise = DATA_BACKEND === 'supabase'
      ? import('./api-supabase.js')
      : import('./api-local.js');
  }
  return implPromise;
};

const call = (name) => (...args) => load().then((impl) => impl[name](...args));

/* Laporan adalah fungsi murni (tanpa backend), jadi boleh tetap sinkron. */
export { buildReport };

/* Batas diskon yang boleh disetujui Kasir sendiri (FR-14). */
export const DISCOUNT_APPROVAL_PERCENT = 10;

export const logActivity = call('logActivity');
export const listActivity = call('listActivity');
export const getSession = call('getSession');
export const touchSession = call('touchSession');
export const login = call('login');
export const logout = call('logout');
export const verifyAdminApproval = call('verifyAdminApproval');
export const listProducts = call('listProducts');
export const listCategories = call('listCategories');
export const saveProduct = call('saveProduct');
export const toggleProduct = call('toggleProduct');
export const deleteProduct = call('deleteProduct');
export const saveCategory = call('saveCategory');
export const deleteCategory = call('deleteCategory');
export const listStockMovements = call('listStockMovements');
export const adjustStock = call('adjustStock');
export const listTransactions = call('listTransactions');
export const getTransaction = call('getTransaction');
export const nextTransactionId = call('nextTransactionId');
export const commitSale = call('commitSale');
export const voidTransaction = call('voidTransaction');
export const listUsers = call('listUsers');
export const saveUser = call('saveUser');
export const toggleUser = call('toggleUser');
export const resetUserPassword = call('resetUserPassword');
export const getMyProfile = call('getMyProfile');
export const updateProfile = call('updateProfile');
export const changePassword = call('changePassword');
export const getSettings = call('getSettings');
export const saveSettings = call('saveSettings');
