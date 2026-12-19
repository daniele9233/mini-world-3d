/**
 * The world is completely hidden (tea page, introduction video): the 3D canvas stops drawing, so that the page in
 * front has the whole computer for itself. Set by the landing once the world is ready, cleared before it shows again.
 * `coperta`: the landing is in front, drawing or not: how fast the world draws says nothing about this computer.
 */
import { create } from 'zustand';

export const useCopertura = create<{ ferma: boolean; coperta: boolean }>(() => ({ ferma: false, coperta: false }));
