import { useTrip } from '../state';
export const asset = (f: string) => `${import.meta.env.BASE_URL}assets/${f}`;
export const isLow = () => useTrip.getState().quality === 'low';
export type Who = 'him' | 'her' | 'painter';
export const characterUrl = (who: Who) => asset(`${{ him: 'shivank', her: 'krishna', painter: 'painter' }[who]}${isLow() ? '-low' : ''}.glb`);
/** a background layer, e.g. 'park-mid' */
export const plateUrl = (name: string) => asset(`${name}${isLow() ? '-low' : ''}.webp`);
export const propsUrl = () => asset('props.glb');
export const props2Url = () => asset('props2.glb');
