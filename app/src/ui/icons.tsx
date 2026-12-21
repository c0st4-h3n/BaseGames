// Ícones do Animô: traço 1,75 e cantos arredondados, como no design system.
// Base: Lucide (ISC). Use sempre por aqui, nunca importe lucide-react direto nas telas.
import type { LucideIcon, LucideProps } from 'lucide-react';
import {
  Bone,
  Brush,
  ChevronLeft,
  Ellipsis,
  Eraser,
  Eye,
  EyeOff,
  Folder,
  GripVertical,
  Footprints,
  Info,
  Lasso,
  Maximize,
  Minimize,
  Mic,
  Move,
  PaintBucket,
  Pencil,
  PenLine,
  Play,
  Plus,
  Redo2,
  Settings,
  Smile,
  Trash2,
  Undo2,
  User,
  X,
} from 'lucide-react';

const wrap = (Icon: LucideIcon) => {
  const Wrapped = ({ size = 20, strokeWidth = 1.75, ...rest }: LucideProps) => (
    <Icon size={size} strokeWidth={strokeWidth} aria-hidden="true" focusable="false" {...rest} />
  );
  Wrapped.displayName = Icon.displayName;
  return Wrapped;
};

export const Icon = {
  back: wrap(ChevronLeft),
  bone: wrap(Bone),
  brush: wrap(Brush),
  bucket: wrap(PaintBucket),
  close: wrap(X),
  eraser: wrap(Eraser),
  eye: wrap(Eye),
  eyeOff: wrap(EyeOff),
  face: wrap(Smile),
  folder: wrap(Folder),
  fullscreen: wrap(Maximize),
  fullscreenExit: wrap(Minimize),
  grip: wrap(GripVertical),
  info: wrap(Info),
  lasso: wrap(Lasso),
  mic: wrap(Mic),
  more: wrap(Ellipsis),
  motion: wrap(Footprints),
  move: wrap(Move),
  pen: wrap(PenLine),
  pencil: wrap(Pencil),
  play: wrap(Play),
  plus: wrap(Plus),
  redo: wrap(Redo2),
  settings: wrap(Settings),
  trash: wrap(Trash2),
  undo: wrap(Undo2),
  user: wrap(User),
};
export type IconName = keyof typeof Icon;
